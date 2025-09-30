"""Sensitive data detection and masking utilities."""
import hashlib
import re
from typing import Dict, List, Tuple


class SensitiveDataProtector:
    """Detect and redact common sensitive data patterns."""

    def __init__(self) -> None:
        self.patterns = {
            "ssn": [
                r"\b\d{3}-?\d{2}-?\d{4}\b",
                r"\b\d{9}\b",
                r"\b\d{3}\s\d{2}\s\d{4}\b",
            ],
            "credit_card": [
                r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b",
                r"\b\d{13,19}\b",
            ],
            "bank_account": [
                r"\b\d{8,12}\b",
                r"routing.*?\d{9}",
            ],
            "phone": [
                r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
                r"\(\d{3}\)\s?\d{3}[-.]?\d{4}",
            ],
            "email": [
                r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
            ],
            "address": [
                r"\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)\b",
            ],
        }
        self.compiled_patterns = {
            category: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
            for category, patterns in self.patterns.items()
        }

    def detect_sensitive_data(self, text: str) -> Dict[str, List[str]]:
        found: Dict[str, List[str]] = {}
        for category, patterns in self.compiled_patterns.items():
            matches: List[str] = []
            for pattern in patterns:
                matches.extend(pattern.findall(text))
            if matches:
                found[category] = list(set(matches))
        return found

    def mask_sensitive_data(self, text: str) -> Tuple[str, Dict[str, List[Dict[str, str]]]]:
        detected = self.detect_sensitive_data(text)
        masked_text = text
        masked_info: Dict[str, List[Dict[str, str]]] = {}
        for category, matches in detected.items():
            masked_info[category] = []
            for match in matches:
                digest = hashlib.md5(match.encode()).hexdigest()
                replacement = f"[{category.upper()}_MASKED_{digest[:8]}]"
                masked_text = masked_text.replace(match, replacement)
                masked_info[category].append({
                    "original": match,
                    "masked": replacement,
                })
        return masked_text, masked_info

    def is_question_about_sensitive_data(self, question: str) -> bool:
        lower = question.lower()
        keywords = [
            "social security",
            "ssn",
            "credit card",
            "card number",
            "bank account",
            "routing number",
            "phone number",
            "address",
            "email address",
            "personal information",
            "private information",
            "confidential",
            "sensitive",
        ]
        return any(keyword in lower for keyword in keywords)

    def create_sensitive_data_warning(self, question: str, detected_types: List[str]) -> str:
        if not detected_types:
            detected_types = ["personal information"]
        categories = ", ".join(detected_types)
        return (
            f"I cannot provide sensitive information such as {categories}. "
            "This information is protected for privacy and security reasons. "
            "Please ask about non-sensitive topics like lease terms, rent schedules, or responsibilities."
        )
