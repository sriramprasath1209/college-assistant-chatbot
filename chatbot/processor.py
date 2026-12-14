"""Text normalization, tokenization, and keyword canonicalization utilities."""

from __future__ import annotations

import re
import unicodedata


STOPWORDS = frozenset(
    {
        "a",
        "about",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "can",
        "could",
        "do",
        "does",
        "for",
        "from",
        "get",
        "give",
        "have",
        "hello",
        "hey",
        "hi",
        "how",
        "i",
        "in",
        "is",
        "know",
        "me",
        "my",
        "of",
        "on",
        "or",
        "please",
        "should",
        "tell",
        "that",
        "the",
        "there",
        "this",
        "to",
        "us",
        "we",
        "what",
        "when",
        "where",
        "which",
        "who",
        "will",
        "with",
        "would",
        "you",
        "your",
    }
)

CONTRACTIONS: tuple[tuple[str, str], ...] = (
    (r"\bwhat's\b", "what is"),
    (r"\bwho's\b", "who is"),
    (r"\bwhere's\b", "where is"),
    (r"\bwhen's\b", "when is"),
    (r"\bhow's\b", "how is"),
    (r"\bit's\b", "it is"),
    (r"\bi'm\b", "i am"),
    (r"\byou're\b", "you are"),
    (r"\bwe're\b", "we are"),
    (r"\bthey're\b", "they are"),
    (r"\bdon't\b", "do not"),
    (r"\bdoesn't\b", "does not"),
    (r"\bcan't\b", "cannot"),
    (r"\bwon't\b", "will not"),
    (r"\bisn't\b", "is not"),
    (r"\baren't\b", "are not"),
    (r"\bi'd\b", "i would"),
    (r"\bi'll\b", "i will"),
    (r"\bi've\b", "i have"),
)

PHRASE_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    (r"\bb\.?\s*tech\b", "b tech"),
    (r"\bm\.?\s*tech\b", "m tech"),
    (r"\bwi[\s\-]?fi\b", "wifi"),
    (r"\be[\s\-]?books?\b", "ebook"),
    (r"\be[\s\-]?mail\b", "email"),
    (r"\bthank\s*you\b", "thank you"),
    (r"\badmit\s*card\b", "hall ticket"),
    (r"\bid\s*card\b", "id card"),
)

CANONICAL_MAP: dict[str, str] = {
    "admissions": "admission",
    "apply": "apply",
    "applying": "apply",
    "applied": "apply",
    "arrears": "arrear",
    "backlogs": "arrear",
    "backlog": "arrear",
    "books": "book",
    "buses": "bus",
    "calendars": "calendar",
    "certificates": "certificate",
    "charges": "fee",
    "charge": "fee",
    "clubs": "club",
    "colleges": "college",
    "companies": "company",
    "complaints": "complaint",
    "counseling": "counselling",
    "counselor": "counselling",
    "counsellor": "counselling",
    "courses": "course",
    "cs": "cse",
    "departments": "department",
    "documents": "document",
    "emails": "email",
    "enrol": "enroll",
    "enrolment": "enrollment",
    "exams": "exam",
    "examination": "exam",
    "examinations": "exam",
    "facilities": "facility",
    "fees": "fee",
    "forms": "form",
    "grades": "grade",
    "grievances": "grievance",
    "hackathons": "hackathon",
    "hostels": "hostel",
    "hours": "hour",
    "installments": "installment",
    "internships": "internship",
    "journals": "journal",
    "labs": "lab",
    "laboratories": "lab",
    "laboratory": "lab",
    "libraries": "library",
    "marks": "mark",
    "masters": "master",
    "mech": "mechanical",
    "methods": "method",
    "numbers": "number",
    "offices": "office",
    "payments": "payment",
    "placements": "placement",
    "policies": "policy",
    "program": "programme",
    "programs": "programme",
    "programmes": "programme",
    "qualifications": "qualification",
    "receipts": "receipt",
    "recruiters": "recruiter",
    "requirements": "requirement",
    "results": "result",
    "rooms": "room",
    "routes": "route",
    "rules": "rule",
    "schedules": "schedule",
    "scholarships": "scholarship",
    "schemes": "scheme",
    "semesters": "semester",
    "services": "service",
    "students": "student",
    "subjects": "subject",
    "timetables": "timetable",
    "timings": "timing",
    "transcripts": "transcript",
    "workshops": "workshop",
    "years": "year",
    "catalogue": "catalog",
    "events": "event",
}


class TextProcessor:
    """Deterministic text normalization and tokenization helper."""

    @staticmethod
    def normalize(text: str) -> str:
        """Lowercase, expand contractions, strip punctuation, and collapse whitespace."""
        if not text:
            return ""
        cleaned = unicodedata.normalize("NFKC", text).lower().strip()
        for pattern, replacement in CONTRACTIONS:
            cleaned = re.sub(pattern, replacement, cleaned)
        for pattern, replacement in PHRASE_REPLACEMENTS:
            cleaned = re.sub(pattern, replacement, cleaned)
        # Preserve apostrophe-free alphanumeric words and spaces
        cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        return cleaned

    @staticmethod
    def tokenize(normalized_text: str) -> list[str]:
        """Split normalized text into tokens."""
        if not normalized_text:
            return []
        return normalized_text.split()

    @staticmethod
    def canonicalize_token(token: str) -> str:
        """Map common inflections and spelling variants to canonical forms."""
        if token in CANONICAL_MAP:
            return CANONICAL_MAP[token]
        if len(token) > 4 and token.endswith("ies"):
            return token[:-3] + "y"
        if len(token) > 4 and token.endswith("ing"):
            base = token[:-3]
            if base in CANONICAL_MAP:
                return CANONICAL_MAP[base]
        return token

    @classmethod
    def canonicalize_tokens(cls, tokens: list[str]) -> list[str]:
        """Canonicalize a sequence of tokens."""
        return [cls.canonicalize_token(tok) for tok in tokens]

    @classmethod
    def content_tokens(cls, tokens: list[str], keep_it: bool = False) -> list[str]:
        """Return canonicalized non-stopword tokens for intent scoring."""
        result: list[str] = []
        for tok in tokens:
            if tok in STOPWORDS:
                continue
            if tok == "it" and not keep_it:
                continue
            result.append(cls.canonicalize_token(tok))
        return result
