"""Retrieval-augmented generation utilities for Agentic V3."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Dict, List, Optional

import chromadb
import tiktoken
from langchain.callbacks import get_openai_callback
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from .services.sensitive_data import SensitiveDataProtector

# Directories
APP_DIR = Path(__file__).resolve().parent
STORAGE_DIR = APP_DIR / "storage"
CONTRACTS_DIR = STORAGE_DIR / "contracts"
PROCESSED_DIR = STORAGE_DIR / "processed"
PERSIST_ROOT = APP_DIR.parent / ".chroma"

CONTRACTS_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
PERSIST_ROOT.mkdir(parents=True, exist_ok=True)

# RAG configuration
CHUNK_SIZE = 1500
CHUNK_OVERLAP = 100
COLLECTION_NAME = "docs"

# Global state
rag_chain = None
vector_store: Optional[Chroma] = None
retriever = None
initialization_status = "Not initialized"
sensitive_data_protector = SensitiveDataProtector()

DOCUMENT_KEYWORDS = [
    "documents",
    "files",
    "leases",
    "contracts",
    "available",
    "access",
    "list documents",
    "show me documents",
    "what leases",
    "what contracts",
]
COMPARISON_KEYWORDS = [
    "compare",
    "difference",
    "between documents",
    "across documents",
    "each document",
    "all documents",
    "contrast",
]


def _ensure_openai_key() -> None:
    if os.getenv("OPENAI_API_KEY"):
        return
    search_paths = [
        APP_DIR.parent.parent / "openai.txt",
        APP_DIR.parent / "openai.txt",
        Path.cwd() / "openai.txt",
    ]
    for path in search_paths:
        if path.exists():
            key = path.read_text(encoding="utf-8").strip()
            if key:
                os.environ.setdefault("OPENAI_API_KEY", key)
                break


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _list_pdfs(root: Path) -> List[Path]:
    if not root.exists():
        return []
    return sorted(path for path in root.rglob("*.pdf") if path.is_file())


def _format_docs(docs) -> str:
    return "\n".join(doc.page_content for doc in docs)


def _count_tokens(text: str, model: str = "gpt-3.5-turbo") -> int:
    try:
        encoding = tiktoken.encoding_for_model(model)
        return len(encoding.encode(text))
    except Exception:
        return int(len(text.split()) * 1.3)


def _is_document_listing_question(question: str) -> bool:
    q = question.lower()
    return any(keyword in q for keyword in DOCUMENT_KEYWORDS)


def _is_comparison_question(question: str) -> bool:
    q = question.lower()
    return any(keyword in q for keyword in COMPARISON_KEYWORDS)


def list_documents() -> List[Dict[str, object]]:
    pdfs = _list_pdfs(CONTRACTS_DIR)
    indexed = vector_store is not None and vector_store._collection.count() > 0
    return [
        {
            "filename": path.name,
            "path": str(path),
            "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
            "indexed": indexed,
        }
        for path in pdfs
    ]


def initialize_rag_system(force: bool = False) -> bool:
    global rag_chain, vector_store, retriever, initialization_status

    _ensure_openai_key()

    if rag_chain is not None and not force:
        initialization_status = "Ready"
        return True

    try:
        initialization_status = "Initializing..."
        PERSIST_ROOT.mkdir(parents=True, exist_ok=True)

        abs_contracts = CONTRACTS_DIR.resolve()
        folder_base = abs_contracts.name or "contracts"
        folder_hash = _sha256_text(str(abs_contracts))[:10]
        persist_dir = PERSIST_ROOT / f"{folder_base}-{folder_hash}"
        persist_dir.mkdir(parents=True, exist_ok=True)

        marker_dir = persist_dir / ".ingested"
        marker_dir.mkdir(parents=True, exist_ok=True)

        embeddings = OpenAIEmbeddings()
        client = chromadb.PersistentClient(path=str(persist_dir))
        vector_store = Chroma(
            client=client,
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
        )

        splitter = recursive_splitter()
        pdfs = _list_pdfs(abs_contracts)
        if not pdfs:
            initialization_status = "Error: No PDFs found"
            return False

        ingested = 0
        for pdf in pdfs:
            try:
                digest = _sha256_file(pdf)[:10]
                marker = marker_dir / f"{pdf.name}-{digest}.done"
                if marker.exists() and not force:
                    continue

                docs = PyMuPDFLoader(str(pdf)).load()
                masked_docs = []
                for doc in docs:
                    masked_content, _ = sensitive_data_protector.mask_sensitive_data(doc.page_content)
                    doc.page_content = masked_content
                    masked_docs.append(doc)
                chunks = splitter.split_documents(masked_docs)
                if chunks:
                    vector_store.add_documents(chunks)
                    ingested += 1
                    marker.write_text("ok", encoding="utf-8")
            except Exception as exc:
                print(f"Failed to index {pdf.name}: {exc}")

        retriever_kwargs = {"search_type": "mmr", "search_kwargs": {"k": 6, "fetch_k": 30, "lambda_mult": 0.3}}
        retriever = vector_store.as_retriever(**retriever_kwargs)

        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "You are a concise assistant for lease documents. Answer only using the provided CONTEXT. "
                "If information is missing reply exactly: Not specified in the provided documents. "
                "Stay focused on the topics explicitly asked by the user and respond with a short paragraph or up to three bullets.",
            ),
            ("human", "Question: {question}\n\nCONTEXT:\n{context}\n\nAnswer:"),
        ])
        llm = ChatOpenAI(temperature=0, max_tokens=300)
        parser = StrOutputParser()

        rag_chain = (
            {
                "context": retriever | _format_docs,
                "question": RunnablePassthrough(),
            }
            | prompt
            | llm
            | parser
        )

        doc_count = vector_store._collection.count()
        initialization_status = f"Ready - {doc_count} documents indexed"
        return True
    except Exception as exc:
        initialization_status = f"Error: {exc}"
        rag_chain = None
        vector_store = None
        retriever = None
        print(f"RAG initialization failed: {exc}")
        return False


def recursive_splitter():
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    return RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)


def get_status() -> Dict[str, object]:
    return {
        "status": initialization_status,
        "ready": rag_chain is not None,
        "documents": list_documents(),
    }


def ask_question(question: str, *, compare: bool = False) -> Dict[str, object]:
    if rag_chain is None:
        return {"error": "RAG system not initialized"}

    cleaned = question.strip()
    if not cleaned:
        return {"error": "Question cannot be empty"}

    if _is_document_listing_question(cleaned):
        docs = list_documents()
        return {
            "answer": "Available documents:\n" + "\n".join(f"- {doc['filename']} ({doc['size_mb']} MB)" for doc in docs),
            "document_listing": True,
        }

    if sensitive_data_protector.is_question_about_sensitive_data(cleaned):
        detected = list(sensitive_data_protector.detect_sensitive_data(cleaned).keys())
        warning = sensitive_data_protector.create_sensitive_data_warning(cleaned, detected)
        return {
            "answer": warning,
            "sensitive_data_blocked": True,
        }

    if compare or _is_comparison_question(cleaned):
        return _compare_across_documents(cleaned)

    retrieved_docs = vector_store.as_retriever().get_relevant_documents(cleaned)
    context = _format_docs(retrieved_docs)
    with get_openai_callback() as cb:
        answer = rag_chain.invoke(cleaned)
        stats = {
            "question_tokens": _count_tokens(cleaned),
            "context_tokens": _count_tokens(context),
            "prompt_tokens": cb.prompt_tokens,
            "completion_tokens": cb.completion_tokens,
            "total_tokens": cb.total_tokens,
        }
    return {"answer": answer, "tokens": stats}


def _compare_across_documents(question: str) -> Dict[str, object]:
    if vector_store is None:
        return {"error": "RAG system not initialized"}

    pdfs = _list_pdfs(CONTRACTS_DIR)
    if not pdfs:
        return {"answer": "No documents available for comparison."}

    responses: List[str] = []
    for pdf in pdfs:
        search_kwargs = {"k": 4, "filter": {"source": str(pdf)}}
        doc_retriever = vector_store.as_retriever(search_type="similarity", search_kwargs=search_kwargs)
        docs = doc_retriever.get_relevant_documents(question)
        context = _format_docs(docs)
        if not context:
            continue
        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "Summarize relevant details for the specified document using only the provided context.",
            ),
            (
                "human",
                "Document: {document}\n\nQuestion: {question}\n\nCONTEXT:\n{context}\n\nSummary:",
            ),
        ])
        chain = prompt | ChatOpenAI(temperature=0, max_tokens=200) | StrOutputParser()
        summary = chain.invoke({"document": pdf.name, "question": question, "context": context})
        responses.append(f"**{pdf.name}**\n{summary}")

    if not responses:
        return {"answer": "No relevant content found for the requested comparison."}

    return {"answer": "\n\n".join(responses), "comparison": True}
