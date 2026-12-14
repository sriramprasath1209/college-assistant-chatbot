# Formal Internship Project Report: CampusQuery — Intelligent College Assistant Chatbot

**Prepared for:** CodSoft Artificial Intelligence Internship (Project 2)  
**Project Title:** CampusQuery — Intelligent College Assistant Chatbot  
**Sample Institution:** Aurelia Institute of Technology *(Fictional Demonstration Institution)*  
**Tagline:** *Your Smart Campus Companion*  

---

## Executive Summary

CampusQuery is a full-stack, rule-based student-support chatbot developed using Python, Flask, HTML5, CSS3, Vanilla JavaScript, and a modular JSON knowledge base. The system demonstrates practical rule-based Artificial Intelligence principles—input normalization, canonical keyword matching, multi-signal pattern scoring, confidence thresholding, ambiguity disambiguation, and session-level contextual follow-up resolution—without relying on external paid AI APIs or machine learning claims.

## 1. System Architecture & Module Responsibilities

- **`config.py`**: Centralizes institutional demonstration branding, disclaimer text, and deterministic rule-engine thresholds (`MATCH_THRESHOLD=0.36`, `CONVERSATION_THRESHOLD=0.55`, `AMBIGUITY_DELTA=0.06`, `AMBIGUITY_CEILING=0.82`).
- **`chatbot/processor.py` (`TextProcessor`)**: Performs Unicode `NFKC` normalization, lowercasing, contraction expansion, phrase standardization (`b.tech` → `b tech`, `wi-fi` → `wifi`, `admit card` → `hall ticket`), punctuation removal, stopword filtering, and canonical token mapping.
- **`chatbot/knowledge_loader.py` (`KnowledgeLoader`, `KnowledgeBase`)**: Automatically discovers, validates, and indexes all 16 JSON files in `data/`, computing deterministic keyword specificity weights (`1 + log((N + 1) / (df + 1))`).
- **`chatbot/rule_engine.py` (`RuleEngine`)**: Evaluates exact normalized patterns (`1.0`), weighted keyword recall (`0.43`), best pattern similarity (`0.35`), and query precision (`0.22`), with specificity bonuses, context boosts, and ambiguity detection.
- **`chatbot/conversation.py` (`ConversationManager`)**: Maintains per-session conversation history and resolves contextual follow-ups across departments, hostel, transport, library, admissions, scholarships, and examinations.
- **`chatbot/response_handler.py` (`ResponseHandler`)**: Coordinates query processing, clarification prompts, fallback responses, and structured JSON payloads.
- **`app.py`**: Exposes the Flask web app (`GET /`) and REST endpoints (`POST /api/chat`, `POST /api/chat/reset`, `GET /api/categories`, `GET /api/suggestions`, `GET /api/health`) with strict input validation and JSON error handlers.

## 2. Knowledge-Base Metrics

- **Domain Categories:** 15 (`general`, `admissions`, `departments`, `fees`, `scholarships`, `academics`, `examinations`, `library`, `hostel`, `transport`, `facilities`, `placements`, `events`, `student_support`, `contacts`)
- **Conversational Intents Module:** 1 (`conversations.json` covering Greeting, Gratitude, Farewell, Identity, and Capabilities)
- **Total Intents:** 86 (81 domain intents + 5 conversational intents)
- **Total Predefined Question Patterns:** 381 variations

## 3. Verification & Test Summary

Automated verification was performed using `pytest` across both the rule-based engine and Flask REST APIs:
- `tests/test_rule_engine.py` & `tests/test_api.py`: **124 passed in 0.52s** covering all 15 domain categories, conversational intents, normalization edge cases, contextual follow-ups, invalid request rejection, and fallback behavior.
