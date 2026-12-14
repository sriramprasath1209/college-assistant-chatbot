"""Session-level conversation state and follow-up query resolution."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field

from chatbot.processor import TextProcessor
from config import Config


@dataclass
class ConversationSession:
    """Stores recent interaction context for a single user session."""

    session_id: str
    last_category: str | None = None
    last_intent: str | None = None
    last_subtopic: str | None = None
    history: list[dict[str, str]] = field(default_factory=list)


class ConversationManager:
    """Tracks per-session state and resolves simple rule-based follow-ups."""

    MAX_SESSIONS = 500

    DEPARTMENT_FOLLOWUPS: dict[str, str] = {
        "it": "tell me about information technology",
        "cse": "tell me about the cse department",
        "ece": "tell me about ece department",
        "mechanical": "tell me about mechanical engineering",
        "mech": "tell me about mechanical engineering",
        "civil": "tell me about civil engineering",
        "pg": "do you offer postgraduate programmes",
        "postgraduate": "do you offer postgraduate programmes",
        "masters": "do you offer postgraduate programmes",
        "duration": "what is the duration of b tech",
    }

    PRONOUN_REWRITES: dict[str, dict[str, str]] = {
        "hostel": {
            "fee": "what is the hostel fee",
            "cost": "what is the hostel fee",
            "rule": "what are the hostel rules",
            "timing": "what are the hostel rules",
            "apply": "how can i apply for a hostel room",
            "register": "how can i apply for a hostel room",
            "room": "what types of hostel rooms are available",
        },
        "transport": {
            "fee": "what are the transportation charges",
            "cost": "what are the transportation charges",
            "route": "what are the available bus routes",
            "timing": "what time do college buses arrive",
            "schedule": "what time do college buses arrive",
            "register": "how can i register for college transport",
            "book": "how can i register for college transport",
        },
        "library": {
            "hour": "what are the library working hours",
            "timing": "what are the library working hours",
            "close": "what are the library working hours",
            "open": "what are the library working hours",
            "borrow": "how many books can i borrow",
            "digital": "does the library provide digital resources",
            "ebook": "does the library provide digital resources",
        },
        "admissions": {
            "document": "what documents are required for admission",
            "certificate": "what documents are required for admission",
            "eligibility": "what are the eligibility requirements",
            "deadline": "what is the last date to apply",
            "close": "what is the last date to apply",
            "fee": "what are the admission charges",
            "status": "how can i check my admission status",
        },
        "scholarships": {
            "eligibility": "who can apply for scholarships",
            "qualify": "who can apply for scholarships",
            "apply": "how can i apply for a scholarship",
            "document": "which documents are needed for scholarship",
            "merit": "is there a scholarship for academic merit",
            "government": "can i apply for government scholarships",
        },
        "examinations": {
            "hall": "how can i download my hall ticket",
            "result": "where can i check my examination results",
            "revaluation": "can i apply for revaluation",
            "arrear": "how can i register for arrear exams",
            "schedule": "when will semester examinations begin",
            "internal": "how are internal marks calculated",
        },
    }

    def __init__(self) -> None:
        self._sessions: dict[str, ConversationSession] = {}

    def get_or_create(self, session_id: str | None = None) -> ConversationSession:
        """Retrieve an existing session or create a new one."""
        if session_id and session_id in self._sessions:
            return self._sessions[session_id]

        sid = session_id.strip() if session_id and session_id.strip() else str(uuid.uuid4())
        if len(self._sessions) >= self.MAX_SESSIONS:
            oldest_key = next(iter(self._sessions))
            self._sessions.pop(oldest_key, None)

        session = ConversationSession(session_id=sid)
        self._sessions[sid] = session
        return session

    def reset(self, session_id: str | None) -> ConversationSession:
        """Clear session context and return a fresh session."""
        if session_id and session_id in self._sessions:
            del self._sessions[session_id]
        return self.get_or_create(session_id)

    def resolve_followup(
        self,
        raw_query: str,
        session: ConversationSession,
    ) -> tuple[str, bool]:
        """
        Resolve contextual follow-up references using predefined rules.

        Returns (effective_query, needs_clarification).
        """
        norm = TextProcessor.normalize(raw_query)
        tokens = TextProcessor.tokenize(norm)
        canonical = [TextProcessor.canonicalize_token(t) for t in tokens]

        if not session.last_category:
            return raw_query, False

        # Department follow-up: e.g., "Tell me about IT", "What about ECE?", "CSE?"
        if session.last_category == "departments":
            for key, rewritten in self.DEPARTMENT_FOLLOWUPS.items():
                if key in tokens or key in canonical:
                    if len(tokens) <= 7:
                        return rewritten, False

        # Pronoun / elliptical follow-up within last category
        has_pronoun = any(p in tokens for p in ("it", "this", "that", "they", "them", "more"))
        if session.last_category in self.PRONOUN_REWRITES and (has_pronoun or len(tokens) <= 5):
            rules = self.PRONOUN_REWRITES[session.last_category]
            for keyword, rewritten in rules.items():
                if keyword in tokens or keyword in canonical:
                    return rewritten, False

        # Pure vague follow-up like "tell me more" or "what about it" with no topic token
        vague_phrases = {
            "tell me more",
            "more details",
            "what about it",
            "tell me about it",
            "explain more",
            "more information",
        }
        if norm in vague_phrases and session.last_category != "departments":
            return raw_query, True

        return raw_query, False

    def record_turn(
        self,
        session: ConversationSession,
        user_message: str,
        bot_response: str,
        category: str | None,
        intent: str | None,
        subtopic: str | None,
    ) -> None:
        """Update session state after a completed turn."""
        if category and category != "conversations":
            session.last_category = category
            session.last_intent = intent
            session.last_subtopic = subtopic

        session.history.append(
            {
                "user": user_message,
                "assistant": bot_response,
                "category": category or "unknown",
                "intent": intent or "unknown",
            }
        )
        if len(session.history) > Config.MAX_HISTORY_TURNS:
            session.history = session.history[-Config.MAX_HISTORY_TURNS :]
