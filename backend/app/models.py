"""SQLAlchemy ORM models for core domain objects."""
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


class Contract(Base):
    __tablename__ = "contracts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    status = Column(String(50), default="pending")
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    clauses = relationship("Clause", back_populates="contract", cascade="all, delete-orphan")
    decisions = relationship("Decision", back_populates="contract", cascade="all, delete-orphan")


class Clause(Base):
    __tablename__ = "clauses"

    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("contracts.id"), nullable=False)
    title = Column(String(255), nullable=False)
    risk_score = Column(Integer, default=0)
    risk_level = Column(String(20), default="low")
    position = Column(Integer, default=0)
    content = Column(Text, nullable=False)

    contract = relationship("Contract", back_populates="clauses")
    suggestions = relationship("Suggestion", back_populates="clause", cascade="all, delete-orphan")


class Suggestion(Base):
    __tablename__ = "suggestions"

    id = Column(Integer, primary_key=True, index=True)
    clause_id = Column(Integer, ForeignKey("clauses.id"), nullable=False)
    title = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)

    clause = relationship("Clause", back_populates="suggestions")


class Decision(Base):
    __tablename__ = "decisions"

    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("contracts.id"), nullable=False)
    clause_id = Column(Integer, ForeignKey("clauses.id"), nullable=False)
    outcome = Column(String(20), default="pending")
    notes = Column(Text, default="")
    decided_at = Column(DateTime, default=datetime.utcnow)

    contract = relationship("Contract", back_populates="decisions")
