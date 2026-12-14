"""Deterministic rule-based intent matching and scoring engine."""

from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher

from chatbot.knowledge_loader import IntentRecord, KnowledgeBase
from chatbot.processor import STOPWORDS, TextProcessor
from config import Config


@dataclass(frozen=True)
class IntentCandidate:
    """Scored candidate intent produced by the rule engine."""

    intent: IntentRecord
    score: float
    matched_keywords: tuple[str, ...]
    exact_match: bool = False


@dataclass(frozen=True)
class MatchResult:
    """Final rule-engine decision for a user query."""

    matched: bool
    ambiguous: bool
    intent: IntentRecord | None
    score: float
    candidates: tuple[IntentCandidate, ...]
    is_conversational: bool = False


class RuleEngine:
    """Rule-based multi-signal pattern and keyword intent classifier."""

    def __init__(
        self,
        knowledge_base: KnowledgeBase,
        match_threshold: float = Config.MATCH_THRESHOLD,
        conversation_threshold: float = Config.CONVERSATION_THRESHOLD,
        ambiguity_delta: float = Config.AMBIGUITY_DELTA,
        ambiguity_ceiling: float = Config.AMBIGUITY_CEILING,
        context_boost: float = Config.CONTEXT_BOOST,
    ) -> None:
        self.kb = knowledge_base
        self.match_threshold = match_threshold
        self.conversation_threshold = conversation_threshold
        self.ambiguity_delta = ambiguity_delta
        self.ambiguity_ceiling = ambiguity_ceiling
        self.context_boost = context_boost

    def match(
        self,
        raw_query: str,
        context_category: str | None = None,
    ) -> MatchResult:
        """Score all intents against the normalized user query and pick the best decision."""
        norm_query = TextProcessor.normalize(raw_query)
        tokens = TextProcessor.tokenize(norm_query)
        if not tokens:
            return MatchResult(
                matched=False,
                ambiguous=False,
                intent=None,
                score=0.0,
                candidates=(),
            )

        # 1. Exact pattern match across all intents (domain first on ties, or conversational)
        exact_domain: list[IntentCandidate] = []
        exact_conv: list[IntentCandidate] = []
        for intent in self.kb.intents:
            if norm_query in intent.normalized_patterns:
                candidate = IntentCandidate(
                    intent=intent,
                    score=1.0,
                    matched_keywords=tuple(sorted(intent.canonical_keywords)),
                    exact_match=True,
                )
                if intent.is_conversational:
                    exact_conv.append(candidate)
                else:
                    exact_domain.append(candidate)

        if exact_domain:
            best = exact_domain[0]
            return MatchResult(
                matched=True,
                ambiguous=False,
                intent=best.intent,
                score=1.0,
                candidates=(best,),
                is_conversational=False,
            )

        if exact_conv:
            best = exact_conv[0]
            return MatchResult(
                matched=True,
                ambiguous=False,
                intent=best.intent,
                score=1.0,
                candidates=(best,),
                is_conversational=True,
            )

        # 2. Score domain intents
        domain_candidates: list[IntentCandidate] = []
        for intent in self.kb.intents:
            if intent.is_conversational:
                continue
            candidate = self._score_intent(
                norm_query=norm_query,
                raw_tokens=tokens,
                intent=intent,
                context_category=context_category,
            )
            if candidate.score > 0.0:
                domain_candidates.append(candidate)

        domain_candidates.sort(key=lambda c: c.score, reverse=True)

        # 3. Score conversational intents (only win if strong conversational match and no strong domain match)
        conv_candidates: list[IntentCandidate] = []
        for intent in self.kb.intents:
            if not intent.is_conversational:
                continue
            candidate = self._score_conversational(norm_query=norm_query, raw_tokens=tokens, intent=intent)
            if candidate.score > 0.0:
                conv_candidates.append(candidate)

        conv_candidates.sort(key=lambda c: c.score, reverse=True)

        top_domain = domain_candidates[0] if domain_candidates else None
        top_conv = conv_candidates[0] if conv_candidates else None

        # Prefer domain intent whenever it clears the match threshold (e.g., "hi, what are the fees?")
        if top_domain and top_domain.score >= self.match_threshold:
            if self._is_ambiguous(domain_candidates):
                top_three = tuple(domain_candidates[:3])
                return MatchResult(
                    matched=False,
                    ambiguous=True,
                    intent=None,
                    score=top_domain.score,
                    candidates=top_three,
                    is_conversational=False,
                )
            return MatchResult(
                matched=True,
                ambiguous=False,
                intent=top_domain.intent,
                score=round(top_domain.score, 4),
                candidates=tuple(domain_candidates[:3]),
                is_conversational=False,
            )

        if top_conv and top_conv.score >= self.conversation_threshold:
            return MatchResult(
                matched=True,
                ambiguous=False,
                intent=top_conv.intent,
                score=round(top_conv.score, 4),
                candidates=(top_conv,),
                is_conversational=True,
            )

        return MatchResult(
            matched=False,
            ambiguous=False,
            intent=None,
            score=round(top_domain.score, 4) if top_domain else 0.0,
            candidates=tuple(domain_candidates[:3]),
            is_conversational=False,
        )

    def _score_intent(
        self,
        norm_query: str,
        raw_tokens: list[str],
        intent: IntentRecord,
        context_category: str | None,
    ) -> IntentCandidate:
        keep_it = intent.intent == "department_it" and (
            context_category == "departments"
            or "department" in raw_tokens
            or "course" in raw_tokens
            or "courses" in raw_tokens
            or "subject" in raw_tokens
            or "subjects" in raw_tokens
            or "information" in raw_tokens
            or norm_query.endswith(" it")
            or norm_query == "it"
        )
        query_content = TextProcessor.content_tokens(raw_tokens, keep_it=keep_it)
        query_set = set(query_content)
        all_canonical = set(TextProcessor.canonicalize_tokens(raw_tokens))

        # Keyword overlap weighted by specificity
        matched_kw = [kw for kw in intent.canonical_keywords if kw in query_set or kw in all_canonical]
        total_kw_weight = sum(self.kb.keyword_weights.get(kw, 1.0) for kw in intent.canonical_keywords)
        matched_kw_weight = sum(self.kb.keyword_weights.get(kw, 1.0) for kw in matched_kw)
        kw_recall = (matched_kw_weight / total_kw_weight) if total_kw_weight > 0 else 0.0

        # Boost when multiple distinct content keywords from the query match this intent
        content_hits = [tok for tok in query_content if tok in intent.canonical_keywords]
        query_precision = (len(content_hits) / len(query_content)) if query_content else 0.0

        # Best pattern similarity across normalized patterns & token F1
        best_pattern_score = 0.0
        for norm_pat, pat_tokens in zip(intent.normalized_patterns, intent.pattern_token_sets):
            seq_ratio = SequenceMatcher(None, norm_query, norm_pat).ratio()
            if query_set and pat_tokens:
                inter = len(query_set & pat_tokens)
                union = len(query_set | pat_tokens)
                jaccard = inter / union if union else 0.0
                pat_cov = inter / len(pat_tokens)
                token_score = 0.5 * jaccard + 0.5 * pat_cov
            else:
                token_score = 0.0
            combined_pat = 0.45 * seq_ratio + 0.55 * token_score
            if combined_pat > best_pattern_score:
                best_pattern_score = combined_pat

        # Require at least one meaningful domain keyword or solid pattern token match
        meaningful_kw_hits = [kw for kw in matched_kw if kw not in STOPWORDS]
        if not meaningful_kw_hits and best_pattern_score < 0.55:
            return IntentCandidate(intent=intent, score=0.0, matched_keywords=())

        # Weighted multi-signal score
        score = 0.35 * best_pattern_score + 0.43 * kw_recall + 0.22 * query_precision

        # Extra bonus when a high-specificity keyword (weight >= 2.5) matches
        max_hit_weight = max((self.kb.keyword_weights.get(kw, 1.0) for kw in meaningful_kw_hits), default=0.0)
        if max_hit_weight >= 2.8 and len(meaningful_kw_hits) >= 1:
            score += 0.08
        if len(meaningful_kw_hits) >= 2:
            score += min(0.10, 0.04 * len(meaningful_kw_hits))

        # Contextual category boost for follow-up queries
        if context_category and intent.category == context_category and len(meaningful_kw_hits) >= 1:
            score += self.context_boost

        score = min(score, 0.98)
        return IntentCandidate(
            intent=intent,
            score=score,
            matched_keywords=tuple(sorted(set(meaningful_kw_hits))),
        )

    def _score_conversational(
        self,
        norm_query: str,
        raw_tokens: list[str],
        intent: IntentRecord,
    ) -> IntentCandidate:
        # Avoid matching conversational intents on long domain sentences
        if len(raw_tokens) > 6:
            return IntentCandidate(intent=intent, score=0.0, matched_keywords=())

        query_set = set(TextProcessor.canonicalize_tokens(raw_tokens))
        matched_kw = [kw for kw in intent.canonical_keywords if kw in query_set]
        best_seq = max(
            (SequenceMatcher(None, norm_query, pat).ratio() for pat in intent.normalized_patterns),
            default=0.0,
        )
        kw_ratio = (len(matched_kw) / len(raw_tokens)) if raw_tokens else 0.0
        score = 0.6 * best_seq + 0.4 * kw_ratio
        return IntentCandidate(
            intent=intent,
            score=min(score, 0.96),
            matched_keywords=tuple(sorted(matched_kw)),
        )

    OVERVIEW_INTENTS = frozenset(
        {
            "college_overview",
            "admission_process",
            "available_departments",
            "tuition_fees",
            "scholarships_overview",
            "library_availability",
            "hostel_availability",
            "bus_facility",
            "placement_cell",
            "college_contact",
        }
    )

    def _is_ambiguous(self, sorted_candidates: list[IntentCandidate]) -> bool:
        if len(sorted_candidates) < 2:
            return False
        top1, top2 = sorted_candidates[0], sorted_candidates[1]
        if top1.score >= self.ambiguity_ceiling:
            return False
        if top2.score < self.match_threshold:
            return False
        # If top candidates share the same category and an overview intent is among them, prefer it
        if top1.intent.category == top2.intent.category and top1.intent.intent in self.OVERVIEW_INTENTS:
            return False
        return (top1.score - top2.score) <= self.ambiguity_delta
