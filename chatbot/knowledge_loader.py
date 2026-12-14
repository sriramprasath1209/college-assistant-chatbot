"""Knowledge-base JSON loader and schema validator."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

from chatbot.processor import TextProcessor


@dataclass(frozen=True)
class IntentRecord:
    """Normalized representation of a single knowledge-base intent."""

    category: str
    category_name: str
    is_conversational: bool
    intent: str
    subtopic: str
    keywords: tuple[str, ...]
    canonical_keywords: frozenset[str]
    patterns: tuple[str, ...]
    normalized_patterns: tuple[str, ...]
    pattern_token_sets: tuple[frozenset[str], ...]
    response: str
    suggestions: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class CategoryRecord:
    """Metadata and sample prompts for one knowledge-base category."""

    category: str
    category_name: str
    description: str
    icon: str
    is_conversational: bool
    intents: tuple[IntentRecord, ...]


class KnowledgeBase:
    """In-memory indexed store of categories, intents, and keyword weights."""

    def __init__(self, categories: list[CategoryRecord]) -> None:
        self.categories: list[CategoryRecord] = categories
        self.domain_categories: list[CategoryRecord] = [
            cat for cat in categories if not cat.is_conversational
        ]
        self.intents: list[IntentRecord] = [
            intent for cat in categories for intent in cat.intents
        ]
        self.intent_by_id: dict[str, IntentRecord] = {
            intent.intent: intent for intent in self.intents
        }
        self.category_by_id: dict[str, CategoryRecord] = {
            cat.category: cat for cat in categories
        }
        self.keyword_weights: dict[str, float] = self._compute_keyword_weights()

    def _compute_keyword_weights(self) -> dict[str, float]:
        """Compute deterministic specificity weights for keywords across intents."""
        doc_freq: dict[str, int] = {}
        total = max(len(self.intents), 1)
        for intent in self.intents:
            for kw in intent.canonical_keywords:
                doc_freq[kw] = doc_freq.get(kw, 0) + 1
        return {
            kw: 1.0 + math.log((total + 1) / (freq + 1))
            for kw, freq in doc_freq.items()
        }

    @property
    def total_patterns(self) -> int:
        return sum(len(intent.patterns) for intent in self.intents)


class KnowledgeLoader:
    """Automatically loads and validates JSON knowledge-base files."""

    REQUIRED_CATEGORY_FIELDS = ("category", "category_name", "intents")
    REQUIRED_INTENT_FIELDS = ("intent", "subtopic", "keywords", "patterns", "response")

    def __init__(self, data_dir: Path | str) -> None:
        self.data_dir = Path(data_dir)

    def load(self) -> KnowledgeBase:
        """Load all JSON files from data_dir and return an indexed KnowledgeBase."""
        if not self.data_dir.exists() or not self.data_dir.is_dir():
            raise FileNotFoundError(f"Knowledge base directory not found: {self.data_dir}")

        json_files = sorted(self.data_dir.glob("*.json"))
        if not json_files:
            raise ValueError(f"No JSON knowledge files found in {self.data_dir}")

        categories: list[CategoryRecord] = []
        seen_categories: set[str] = set()
        seen_intents: set[str] = set()

        for file_path in json_files:
            with file_path.open("r", encoding="utf-8") as handle:
                raw = json.load(handle)

            self._validate_category(raw, file_path)
            cat_id = raw["category"].strip()
            if cat_id in seen_categories:
                raise ValueError(f"Duplicate category '{cat_id}' in {file_path.name}")
            seen_categories.add(cat_id)

            is_conv = bool(raw.get("is_conversational", False))
            intent_records: list[IntentRecord] = []

            for raw_intent in raw["intents"]:
                self._validate_intent(raw_intent, file_path)
                intent_id = raw_intent["intent"].strip()
                if intent_id in seen_intents:
                    raise ValueError(f"Duplicate intent '{intent_id}' in {file_path.name}")
                seen_intents.add(intent_id)

                keywords = tuple(str(k).strip().lower() for k in raw_intent["keywords"] if str(k).strip())
                canonical_kw_list: list[str] = []
                for kw in keywords:
                    norm_kw = TextProcessor.normalize(kw)
                    for tok in TextProcessor.tokenize(norm_kw):
                        canonical_kw_list.append(TextProcessor.canonicalize_token(tok))

                patterns = tuple(str(p).strip() for p in raw_intent["patterns"] if str(p).strip())
                norm_patterns = tuple(TextProcessor.normalize(p) for p in patterns)
                pattern_token_sets = tuple(
                    frozenset(
                        TextProcessor.content_tokens(
                            TextProcessor.tokenize(np),
                            keep_it=("information technology" in np or intent_id == "department_it"),
                        )
                    )
                    for np in norm_patterns
                )

                suggestions = tuple(
                    str(s).strip() for s in raw_intent.get("suggestions", []) if str(s).strip()
                )

                intent_records.append(
                    IntentRecord(
                        category=cat_id,
                        category_name=raw["category_name"].strip(),
                        is_conversational=is_conv,
                        intent=intent_id,
                        subtopic=raw_intent["subtopic"].strip(),
                        keywords=keywords,
                        canonical_keywords=frozenset(canonical_kw_list),
                        patterns=patterns,
                        normalized_patterns=norm_patterns,
                        pattern_token_sets=pattern_token_sets,
                        response=raw_intent["response"].strip(),
                        suggestions=suggestions,
                    )
                )

            categories.append(
                CategoryRecord(
                    category=cat_id,
                    category_name=raw["category_name"].strip(),
                    description=raw.get("description", "").strip(),
                    icon=raw.get("icon", "folder").strip(),
                    is_conversational=is_conv,
                    intents=tuple(intent_records),
                )
            )

        return KnowledgeBase(categories)

    def _validate_category(self, raw: dict, file_path: Path) -> None:
        if not isinstance(raw, dict):
            raise ValueError(f"Invalid JSON object in {file_path.name}")
        for field_name in self.REQUIRED_CATEGORY_FIELDS:
            if field_name not in raw or not raw[field_name]:
                raise ValueError(f"Missing required field '{field_name}' in {file_path.name}")
        if not isinstance(raw["intents"], list):
            raise ValueError(f"'intents' must be a list in {file_path.name}")

    def _validate_intent(self, raw_intent: dict, file_path: Path) -> None:
        if not isinstance(raw_intent, dict):
            raise ValueError(f"Invalid intent entry in {file_path.name}")
        for field_name in self.REQUIRED_INTENT_FIELDS:
            if field_name not in raw_intent or not raw_intent[field_name]:
                raise ValueError(
                    f"Missing required intent field '{field_name}' in {file_path.name}"
                )
