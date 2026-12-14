"""High-level orchestration for query processing, context, and API responses."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from chatbot.conversation import ConversationManager
from chatbot.knowledge_loader import KnowledgeBase, KnowledgeLoader
from chatbot.rule_engine import RuleEngine
from config import Config, DATA_DIR


FALLBACK_RESPONSE = (
    "I'm sorry, I couldn't find a relevant answer in my knowledge base. "
    "You can ask me about admissions, courses, fees, examinations or campus facilities."
)

DEFAULT_SUGGESTIONS = [
    "How can I apply for admission?",
    "What departments are available?",
    "What are the fees?",
    "When will semester examinations begin?",
]

WELCOME_CARDS = [
    {
        "title": "Admission Process",
        "description": "Application portal, eligibility, and document checklist",
        "query": "What is the admission process?",
        "category": "admissions",
        "icon": "file-signature",
    },
    {
        "title": "Available Departments",
        "description": "CSE, IT, ECE, Mechanical & Civil Engineering tracks",
        "query": "What departments are available?",
        "category": "departments",
        "icon": "layers",
    },
    {
        "title": "Fee Structure",
        "description": "Tuition guidance, payment methods, and receipts",
        "query": "Tell me about the fee structure.",
        "category": "fees",
        "icon": "credit-card",
    },
    {
        "title": "Examination Details",
        "description": "Timetables, hall tickets, results, and revaluation",
        "query": "When will semester examinations begin?",
        "category": "examinations",
        "icon": "clipboard-check",
    },
    {
        "title": "Hostel Facilities",
        "description": "On-campus accommodation, room types, and rules",
        "query": "Does the college provide hostel facilities?",
        "category": "hostel",
        "icon": "home",
    },
    {
        "title": "Placement Information",
        "description": "Career cell, training workshops, and internships",
        "query": "Does the college have a placement cell?",
        "category": "placements",
        "icon": "briefcase",
    },
]


class ResponseHandler:
    """Coordinates knowledge loading, conversation state, and rule matching."""

    def __init__(self, data_dir: Path | str = DATA_DIR) -> None:
        self.kb: KnowledgeBase = KnowledgeLoader(data_dir).load()
        self.engine = RuleEngine(self.kb)
        self.conversations = ConversationManager()

    def handle_message(self, message: str, session_id: str | None = None) -> dict[str, Any]:
        """Process a user query and return a structured JSON-serializable response."""
        session = self.conversations.get_or_create(session_id)
        cleaned_message = message.strip()

        effective_query, needs_clarification = self.conversations.resolve_followup(
            cleaned_message, session
        )

        if needs_clarification:
            topic = session.last_subtopic or session.last_category or "that topic"
            suggestions = self._suggestions_for_category(session.last_category)
            clarification_msg = (
                f"Could you clarify what specific aspect of {topic} you would like to know about? "
                "You can pick one of the follow-up options below."
            )
            self.conversations.record_turn(
                session=session,
                user_message=cleaned_message,
                bot_response=clarification_msg,
                category=session.last_category,
                intent="clarification",
                subtopic=session.last_subtopic,
            )
            return {
                "success": True,
                "session_id": session.session_id,
                "category": session.last_category or "general",
                "category_name": self._category_name(session.last_category),
                "intent": "clarification",
                "subtopic": session.last_subtopic or "Clarification",
                "confidence": 0.5,
                "response": clarification_msg,
                "suggestions": suggestions,
                "ambiguous": True,
                "is_fallback": False,
            }

        result = self.engine.match(
            effective_query,
            context_category=session.last_category,
        )

        if result.ambiguous and result.candidates:
            candidate_labels = [c.intent.subtopic for c in result.candidates[:3]]
            clarify_queries = [c.intent.patterns[0].capitalize() + "?" for c in result.candidates[:3]]
            clarify_msg = (
                "Your question could relate to multiple topics: "
                + ", ".join(candidate_labels)
                + ". Could you please clarify which one you meant?"
            )
            self.conversations.record_turn(
                session=session,
                user_message=cleaned_message,
                bot_response=clarify_msg,
                category=None,
                intent="ambiguous",
                subtopic="Disambiguation",
            )
            return {
                "success": True,
                "session_id": session.session_id,
                "category": "clarification",
                "category_name": "Clarification Needed",
                "intent": "ambiguous",
                "subtopic": "Clarification Needed",
                "confidence": round(result.score, 2),
                "response": clarify_msg,
                "suggestions": clarify_queries,
                "ambiguous": True,
                "is_fallback": False,
            }

        if result.matched and result.intent is not None:
            intent = result.intent
            suggestions = list(intent.suggestions) if intent.suggestions else DEFAULT_SUGGESTIONS[:3]
            self.conversations.record_turn(
                session=session,
                user_message=cleaned_message,
                bot_response=intent.response,
                category=intent.category,
                intent=intent.intent,
                subtopic=intent.subtopic,
            )
            return {
                "success": True,
                "session_id": session.session_id,
                "category": intent.category,
                "category_name": intent.category_name,
                "intent": intent.intent,
                "subtopic": intent.subtopic,
                "confidence": round(result.score, 2),
                "response": intent.response,
                "suggestions": suggestions,
                "ambiguous": False,
                "is_fallback": False,
            }

        self.conversations.record_turn(
            session=session,
            user_message=cleaned_message,
            bot_response=FALLBACK_RESPONSE,
            category=None,
            intent="unknown",
            subtopic="Unknown Query",
        )
        return {
            "success": True,
            "session_id": session.session_id,
            "category": "fallback",
            "category_name": "General Guidance",
            "intent": "unknown",
            "subtopic": "Unrecognized Query",
            "confidence": round(result.score, 2),
            "response": FALLBACK_RESPONSE,
            "suggestions": DEFAULT_SUGGESTIONS,
            "ambiguous": False,
            "is_fallback": True,
        }

    def reset_session(self, session_id: str | None) -> str:
        """Reset conversation state and return the active session ID."""
        session = self.conversations.reset(session_id)
        return session.session_id

    def get_categories(self) -> list[dict[str, Any]]:
        """Return metadata and sample prompts for the 15 domain categories."""
        items: list[dict[str, Any]] = []
        for cat in self.kb.domain_categories:
            sample_questions = [
                intent.patterns[0].capitalize() + "?" if not intent.patterns[0].endswith("?") else intent.patterns[0]
                for intent in cat.intents[:4]
                if intent.patterns
            ]
            items.append(
                {
                    "category": cat.category,
                    "category_name": cat.category_name,
                    "description": cat.description,
                    "icon": cat.icon,
                    "intent_count": len(cat.intents),
                    "sample_questions": sample_questions,
                }
            )
        return items

    def get_suggestions(self) -> dict[str, Any]:
        """Return welcome suggestion cards and quick common questions."""
        return {
            "welcome_cards": WELCOME_CARDS,
            "common_questions": [
                {"label": "Admission Process", "query": "How can I apply for admission?"},
                {"label": "Attendance Rules", "query": "What is the attendance requirement?"},
                {"label": "Fee Structure", "query": "What are the fees?"},
                {"label": "Exam Schedule", "query": "When will semester examinations begin?"},
                {"label": "Library Hours", "query": "What are the library working hours?"},
                {"label": "Placement Cell", "query": "Does the college have a placement cell?"},
            ],
        }

    def get_health(self) -> dict[str, Any]:
        """Return knowledge base and engine health summary."""
        return {
            "status": "ok",
            "app": Config.APP_NAME,
            "institution": Config.INSTITUTION_NAME,
            "engine": "rule-based-intent-matcher",
            "categories_count": len(self.kb.domain_categories),
            "total_intents": len(self.kb.intents),
            "total_patterns": self.kb.total_patterns,
        }

    def _suggestions_for_category(self, category: str | None) -> list[str]:
        if not category or category not in self.kb.category_by_id:
            return DEFAULT_SUGGESTIONS
        cat = self.kb.category_by_id[category]
        return [intent.patterns[0].capitalize() + "?" for intent in cat.intents[:3] if intent.patterns]

    def _category_name(self, category: str | None) -> str:
        if not category or category not in self.kb.category_by_id:
            return "General Guidance"
        return self.kb.category_by_id[category].category_name
