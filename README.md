# CampusQuery — Intelligent College Assistant Chatbot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1.3-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Pytest](https://img.shields.io/badge/Tests-124%20Passed-2E7D32?style=flat-square&logo=pytest&logoColor=white)](tests/)
[![Engine](https://img.shields.io/badge/Engine-Rule--Based%20NLP-2B7FFF?style=flat-square)](chatbot/rule_engine.py)

A full-stack, deterministic, rule-based student-support web application built with **Python**, **Flask**, and a modular **JSON Knowledge Base**, designed for **Aurelia Institute of Technology** (*Sample Model*).

> **Sample Model Notice:** *Aurelia Institute of Technology* is a fictional demonstration institution created for an Artificial Intelligence internship project (CodSoft AI Internship — Project 2). Placeholder contacts, sample timings, and illustrative academic guidelines do not represent verified real-world institutional policies.

---

## Table of Contents

1. [Professional Project Overview](#1-professional-project-overview)
2. [Key Features](#2-key-features)
3. [System Architecture](#3-system-architecture)
4. [Technology Stack](#4-technology-stack)
5. [Project Directory Structure](#5-project-directory-structure)
6. [Installation and Setup](#6-installation-and-setup)
7. [Environment Configuration](#7-environment-configuration)
8. [Running the Application](#8-running-the-application)
9. [Application Workflow](#9-application-workflow)
10. [API Documentation](#10-api-documentation)
11. [Knowledge-Base & State Design](#11-knowledge-base--state-design)
12. [Screenshots and Visual Assets](#12-screenshots-and-visual-assets)
13. [Usage Instructions](#13-usage-instructions)
14. [Security Considerations](#14-security-considerations)
15. [Future Enhancements](#15-future-enhancements)
16. [Contribution Guidelines](#16-contribution-guidelines)
17. [License](#17-license)
18. [Author Information](#18-author-information)

---

## 1. Professional Project Overview

**CampusQuery** is a standalone conversational student-support platform that provides prospective applicants, enrolled students, parents, and campus visitors with structured, immediate answers regarding admissions, academic programmes, fees, scholarships, examinations, library services, hostel facilities, campus transportation, placements, events, and student support.

Rather than wrapping external generative LLM APIs, CampusQuery executes **100% locally** using a deterministic Python rule-based matching engine. Every incoming query undergoes Unicode normalization, contraction expansion, canonical token mapping, multi-signal intent scoring, ambiguity disambiguation, and session-level follow-up resolution against an externalized 16-file JSON knowledge base.

---

## 2. Key Features

- **Local Rule-Based Intent Recognition:** Combines exact pattern matching, inverse-frequency keyword specificity weighting, pattern token overlap, and `difflib.SequenceMatcher` string similarity without paid AI APIs or external model dependencies.
- **Comprehensive Modular Knowledge Base:** Organizes **86 intents** (**81 domain intents** across 15 institutional categories + **5 conversational intents**) and **382 predefined question patterns** into standalone JSON files loaded automatically at startup.
- **Text Normalization & Canonicalization:** Processes uppercase/lowercase text, extra whitespace, punctuation variations, English contractions (`what's`, `i'm`, `don't`), and campus aliases (`b.tech`, `wi-fi`, `admit card`, `mech`, `cs`).
- **Session-Aware Follow-Up Resolution:** Resolves contextual references across multi-turn conversations (e.g., querying available departments followed by `"Tell me about IT."`, or asking `"How much does it cost?"` after a hostel or transport inquiry).
- **Ambiguity Detection & Graceful Fallbacks:** Prompts users to clarify when top candidate intents score within a configurable ambiguity delta, and returns structured guidance for unrecognized queries.
- **Responsive Single-Page Web Interface:** Features a clean **Home** welcome view with a low-intensity campus backdrop and quick-topic pills, a contained **Chat** workspace with **Common Questions** chips and follow-up suggestion pills, and a **Help** view presenting Admissions Office placeholder details.
- **Automated Test Coverage:** Includes `124` automated unit and integration tests covering all 15 categories, conversational rules, text normalization, contextual follow-ups, REST API validation, and HTTP error handlers.

---

## 3. System Architecture

CampusQuery separates presentation, HTTP transport, conversation state, deterministic scoring, and external knowledge storage into independent modules:

```mermaid
flowchart TD
    UI["Client Browser (HTML5 / CSS3 / Vanilla JS)"] -->|"HTTP GET / & JSON REST APIs"| Flask["Flask App Factory (app.py)"]
    Flask -->|"Delegate Request"| Handler["ResponseHandler (chatbot/response_handler.py)"]
    Handler -->|"Session Lookup & Follow-Up Rules"| Conv["ConversationManager (chatbot/conversation.py)"]
    Handler -->|"Score Query"| Engine["RuleEngine (chatbot/rule_engine.py)"]
    Engine -->|"Normalize & Canonicalize"| Proc["TextProcessor (chatbot/processor.py)"]
    Engine -->|"Read Indexed Intents & Weights"| KB["KnowledgeBase (chatbot/knowledge_loader.py)"]
    Loader["KnowledgeLoader"] -->|"Startup Load & Schema Validation"| Data[("External JSON Files: data/*.json")]
    Loader --> KB
```

### Module Responsibilities

| Component | File | Responsibility |
| :--- | :--- | :--- |
| **Web & API Layer** | [app.py](app.py) | Flask app factory (`create_app`), HTML rendering, request validation, JSON REST routes, and global error handlers. |
| **Configuration** | [config.py](config.py) | Centralizes paths (`BASE_DIR`, `DATA_DIR`), application metadata, and tunable rule-engine thresholds. |
| **Orchestration** | [chatbot/response_handler.py](chatbot/response_handler.py) | Coordinates conversation lookup, follow-up rewriting, engine scoring, clarification/fallback handling, and response payloads. |
| **Rule Engine** | [chatbot/rule_engine.py](chatbot/rule_engine.py) | Computes multi-signal intent scores, resolves conversational vs. domain priority, and detects near-tie ambiguity. |
| **Text Processor** | [chatbot/processor.py](chatbot/processor.py) | Performs `NFKC` normalization, contraction expansion, phrase replacement, stopword filtering, and canonicalization. |
| **Knowledge Loader** | [chatbot/knowledge_loader.py](chatbot/knowledge_loader.py) | Discovers, validates, and indexes `data/*.json` files and computes deterministic keyword specificity weights. |
| **Session State** | [chatbot/conversation.py](chatbot/conversation.py) | Manages bounded in-memory `ConversationSession` objects (`MAX_SESSIONS = 500`) and rule-based follow-up rewrites. |

---

## 4. Technology Stack

| Layer | Technology | Version / Notes |
| :--- | :--- | :--- |
| **Language** | Python | 3.10+ (verified on Python 3.14.6) |
| **Web Framework** | Flask | `3.1.3` |
| **WSGI Server** | Gunicorn | `23.0.0` (configured via `Procfile`) |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript | Server-rendered Jinja2 template + browser `fetch` API & `localStorage` |
| **NLP / Matching** | Python Standard Library | `re`, `unicodedata`, `difflib.SequenceMatcher`, `math`, `json` |
| **Data Storage** | JSON + In-Memory Store | 16 modular JSON files in `data/`; bounded session state in memory |
| **Testing** | Pytest | `9.2.0` (`124` unit & API tests) |

---

## 5. Project Directory Structure

```text
college-assistant-chatbot/
├── app.py                        # Flask application factory and REST endpoints
├── config.py                     # App metadata and rule-engine configuration constants
├── requirements.txt              # Pinned Python dependencies
├── pytest.ini                    # Pytest discovery and Python path configuration
├── Procfile                      # Gunicorn production process declaration
├── README.md                     # Project documentation
├── .gitignore                    # Git exclusion rules
├── chatbot/
│   ├── __init__.py               # Public package exports
│   ├── processor.py              # Text normalization, tokenization, canonicalization
│   ├── knowledge_loader.py       # JSON schema validator and KnowledgeBase indexer
│   ├── rule_engine.py            # Multi-signal intent scorer and ambiguity detector
│   ├── conversation.py           # Session state and contextual follow-up resolver
│   └── response_handler.py       # End-to-end query orchestration and response formatter
├── data/
│   ├── general.json              # Overview, location, history, vision, mission
│   ├── admissions.json           # Application process, eligibility, forms, documents
│   ├── departments.json          # CSE, IT, ECE, Mechanical, Civil, B.Tech/M.Tech info
│   ├── fees.json                 # Tuition, admission charges, payment modes, refunds
│   ├── scholarships.json         # Merit waivers, government schemes, eligibility
│   ├── academics.json            # Calendar, working hours, attendance, semesters, faculty
│   ├── examinations.json         # Timetables, hall tickets, CIA, results, revaluation
│   ├── library.json              # Availability, timings, OPAC search, borrowing, e-books
│   ├── hostel.json               # Accommodation, room types, fee guidance, rules
│   ├── transport.json            # Bus facility, routes, fees, timings, registration
│   ├── facilities.json           # Labs, campus Wi-Fi, cafeteria, sports, health centre
│   ├── placements.json           # Placement cell, training, recruiters, internships
│   ├── events.json               # Technical events, cultural fests, clubs, hackathons
│   ├── student_support.json      # Helpdesk, grievances, counselling, ID cards, bonafide
│   ├── contacts.json             # Contact notices, office hours, principal's office
│   └── conversations.json        # Greeting, gratitude, farewell, identity, capabilities
├── templates/
│   └── index.html                # Responsive Home, Chat, and Help views
├── static/
│   ├── css/
│   │   └── style.css             # Application theme, responsive layout, chat styling
│   ├── js/
│   │   └── script.js             # Frontend view routing, API client, chat rendering
│   └── images/
│       ├── aurelia-logo.svg      # Vector brand emblem
│       └── campus-bg.jpg         # Low-intensity campus background image for Home view
├── tests/
│   ├── test_rule_engine.py       # Engine, category, normalization, and follow-up tests
│   └── test_api.py               # Flask endpoint integration and error-handling tests
├── docs/
│   └── PROJECT_REPORT.md         # Structured project report draft
└── screenshots/
    ├── home-view.jpg             # Home landing screen with low-intensity campus backdrop
    ├── chat-view.jpg             # Interactive Chat workspace with rule-based responses
    └── help-view.jpg             # Admissions Office placeholder directory card
```

---

## 6. Installation and Setup

### Prerequisites

- **Python 3.10 or higher**
- **pip** and **venv**
- **Git**

### Local Setup

```bash
# 1. Clone the repository
git clone https://github.com/sriramprasath1209/college-assistant-chatbot.git
cd college-assistant-chatbot

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows (PowerShell/CMD)

# 3. Install dependencies
pip install -r requirements.txt
```

---

## 7. Environment Configuration

Runtime server options are read from environment variables in [app.py](app.py), while institutional metadata and matching parameters live in [config.py](config.py).

### Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `PORT` | `5001` | TCP port used when running `python app.py` directly. |
| `FLASK_DEBUG` | `false` | Enables Flask debug mode when set to `"true"` (case-insensitive). |

### Rule-Engine & Application Constants (`Config` in `config.py`)

| Parameter | Default Value | Purpose |
| :--- | :--- | :--- |
| `MATCH_THRESHOLD` | `0.36` | Minimum score required for a domain intent match before falling back. |
| `CONVERSATION_THRESHOLD` | `0.55` | Minimum score required for conversational intents (`greeting`, `farewell`, etc.). |
| `AMBIGUITY_DELTA` | `0.06` | Maximum score gap between top-2 intents that triggers a clarification prompt. |
| `AMBIGUITY_CEILING` | `0.82` | Score above which the top intent is treated as unambiguous regardless of gap. |
| `CONTEXT_BOOST` | `0.14` | Score bonus added when a follow-up query matches `session.last_category`. |
| `MAX_HISTORY_TURNS` | `25` | Maximum conversation turns retained per in-memory `ConversationSession`. |
| `MAX_MESSAGE_LENGTH` | `500` | Maximum allowed character length for incoming `/api/chat` messages. |
| `SECRET_KEY` | Development key | Replace with a secure environment-supplied secret before production deployment. |

---

## 8. Running the Application

### Development Server

```bash
source .venv/bin/activate
python app.py
```

Open `http://127.0.0.1:5001` in your browser.

To specify a custom port or enable debug reloader during development:

```bash
PORT=5050 FLASK_DEBUG=true python app.py
```

### Production WSGI Server

A [Procfile](Procfile) is included for WSGI deployment with Gunicorn:

```bash
gunicorn app:app
```

### Running the Automated Test Suite

```bash
.venv/bin/pytest -v
```

`pytest.ini` configures `pythonpath = .` and `testpaths = tests`. The test suite in `tests/test_rule_engine.py` and `tests/test_api.py` contains **124 tests** covering all 15 domain categories, conversational intents, normalization rules, follow-ups, fallback behavior, and Flask API validation.

---

## 9. Application Workflow

```mermaid
sequenceDiagram
    actor User
    participant UI as Frontend (script.js)
    participant API as Flask (/api/chat)
    participant RH as ResponseHandler
    participant CM as ConversationManager
    participant RE as RuleEngine

    User->>UI: Submits natural-language question
    UI->>API: POST /api/chat { message, session_id }
    API->>API: Validate JSON, non-empty string, <= 500 chars
    API->>RH: handle_message(message, session_id)
    RH->>CM: get_or_create(session_id) & resolve_followup()
    alt Vague pronoun follow-up
        RH-->>API: Clarification prompt + category suggestions
    else Resolved query
        RH->>RE: match(effective_query, context_category)
        RE-->>RH: MatchResult (exact / scored / ambiguous / unmatched)
        RH->>CM: record_turn(...)
        RH-->>API: Structured JSON response
    end
    API-->>UI: 200 OK { category, intent, confidence, response, suggestions }
    UI-->>User: Render bot card + clickable follow-up chips
```

### Scoring Pipeline (`RuleEngine.match`)

1. **Exact Normalized Pattern Check:** If `TextProcessor.normalize(query)` equals any normalized pattern, it returns immediately with confidence `1.0` (domain intents take precedence over conversational intents on ties).
2. **Multi-Signal Domain Scoring:** Each domain intent is scored using:
   - **Weighted Keyword Recall (`0.43`):** Specificity-weighted overlap against `intent.canonical_keywords`, where weights are computed at load time as `1.0 + log((total_intents + 1) / (doc_freq + 1))`.
   - **Best Pattern Similarity (`0.35`):** Combines `SequenceMatcher` ratio (`0.45`) and content-token Jaccard/coverage score (`0.55`) across the intent's predefined patterns.
   - **Query Precision (`0.22`):** Ratio of meaningful query tokens matching the intent's keywords.
   - **Bonuses:** Adds specificity and multi-keyword hit bonuses, plus `CONTEXT_BOOST` (`0.14`) when matching the active session's previous category.
3. **Conversational Priority Guard:** Conversational intents (`<= 6` tokens) only fire when no domain intent meets `MATCH_THRESHOLD`, ensuring mixed inputs like `"hi, tell me about scholarships"` route to `scholarships_overview`.

---

## 10. API Documentation

All API responses return `application/json`. Unhandled exceptions and invalid requests return sanitized JSON error payloads without exposing stack traces.

| Endpoint | Method | Purpose | Success Code |
| :--- | :---: | :--- | :---: |
| `/` | `GET` | Renders the single-page web application (`templates/index.html`). | `200` |
| `/api/chat` | `POST` | Processes a user message and returns the matched intent and response. | `200` |
| `/api/chat/reset` | `POST` | Resets server-side conversation context for a session. | `200` |
| `/api/categories` | `GET` | Returns metadata and sample questions for all 15 domain categories. | `200` |
| `/api/suggestions` | `GET` | Returns welcome cards and quick common-question chip definitions. | `200` |
| `/api/health` | `GET` | Returns application status and loaded knowledge-base counts. | `200` |

### `POST /api/chat`

**Request Body:**

```json
{
  "message": "What departments are available?",
  "session_id": "optional-uuid-string"
}
```

**Success Response (`200 OK`):**

```json
{
  "success": true,
  "session_id": "9c8d2a1b-4e18-4b00-9121-d9c439aa0001",
  "category": "departments",
  "category_name": "Departments and Courses",
  "intent": "available_departments",
  "subtopic": "Available Departments",
  "confidence": 1.0,
  "response": "Aurelia Institute of Technology offers five core engineering departments: Computer Science Engineering (CSE), Information Technology (IT), Electronics and Communication Engineering (ECE), Mechanical Engineering (ME), and Civil Engineering (CE). You can ask about any specific department for details.",
  "suggestions": [
    "Tell me about the CSE department.",
    "Tell me about Information Technology.",
    "What is the duration of B.Tech?"
  ],
  "ambiguous": false,
  "is_fallback": false
}
```

**Validation & Error Responses:**

| HTTP Status | Trigger | Example Response |
| :---: | :--- | :--- |
| `400` | Non-JSON body, invalid JSON, empty/whitespace message, non-string `message`/`session_id`, or `> 500` characters | `{"success": false, "error": "Please enter a non-empty message before sending."}` |
| `404` | Unknown `/api/*` route | `{"success": false, "error": "API endpoint not found."}` |
| `405` | Disallowed HTTP method (e.g., `GET /api/chat`) | `{"success": false, "error": "HTTP method not allowed."}` |
| `500` | Unexpected server exception | `{"success": false, "error": "An unexpected internal error occurred. Please try again."}` |

### `POST /api/chat/reset`

**Request Body (optional):** `{"session_id": "existing-session-id"}`  
**Response (`200 OK`):** `{"success": true, "session_id": "<active-or-new-session-id>"}`

### `GET /api/health`

**Response (`200 OK`):**

```json
{
  "success": true,
  "status": "ok",
  "app": "CampusQuery",
  "institution": "Aurelia Institute of Technology",
  "engine": "rule-based-intent-matcher",
  "categories_count": 15,
  "total_intents": 86,
  "total_patterns": 382
}
```

---

## 11. Knowledge-Base & State Design

CampusQuery intentionally avoids an external database engine in favor of version-controlled JSON knowledge files and lightweight session state:

### External JSON Schema (`data/*.json`)

Every category file is validated at startup by `KnowledgeLoader` in [chatbot/knowledge_loader.py](chatbot/knowledge_loader.py):

```json
{
  "category": "admissions",
  "category_name": "Admissions and Enrolment",
  "description": "Application procedure, eligibility criteria, required documents, application tracking, and deadlines.",
  "icon": "file-signature",
  "is_conversational": false,
  "intents": [
    {
      "intent": "admission_process",
      "subtopic": "Admission Process",
      "keywords": ["admission", "apply", "process", "join", "register"],
      "patterns": ["how can i apply for admission", "what is the admission process"],
      "response": "...",
      "suggestions": ["What are the eligibility requirements?"]
    }
  ]
}
```

### Knowledge-Base Coverage

| File | Category | Intents |
| :--- | :--- | :---: |
| `data/general.json` | General College Information | 5 |
| `data/admissions.json` | Admissions and Enrolment | 6 |
| `data/departments.json` | Departments and Courses | 8 |
| `data/fees.json` | Fees and Payments | 6 |
| `data/scholarships.json` | Scholarships and Financial Assistance | 5 |
| `data/academics.json` | Academic Information | 5 |
| `data/examinations.json` | Examinations and Results | 6 |
| `data/library.json` | Library Facilities | 5 |
| `data/hostel.json` | Hostel and Accommodation | 5 |
| `data/transport.json` | Transportation Facilities | 5 |
| `data/facilities.json` | Campus Facilities | 5 |
| `data/placements.json` | Placements and Career Development | 5 |
| `data/events.json` | Student Activities and Events | 5 |
| `data/student_support.json` | Student Support and Grievances | 5 |
| `data/contacts.json` | Contact and General Assistance | 5 |
| `data/conversations.json` | Conversational Intents *(non-domain)* | 5 |
| **Total** | **15 Domain + 1 Conversational** | **86 Intents (382 Patterns)** |

### Session Persistence

- **Backend (`ConversationManager`):** Stores up to `500` active `ConversationSession` instances in memory, each retaining `last_category`, `last_intent`, `last_subtopic`, and up to `25` recent turns (`MAX_HISTORY_TURNS`).
- **Frontend (`script.js`):** Persists the active chat log in browser `localStorage` (`campusquery_conversations_v1`) and resets both server session context and client state whenever **Start Chatting** is clicked from the Home screen.

---

## 12. Screenshots and Visual Assets

### Home View
Welcome screen featuring the low-intensity campus background, **Start Chatting** action, and quick-topic pills.

![CampusQuery Home View](screenshots/home-view.jpg)

### Chat Workspace
Interactive conversation container with category/subtopic badges, follow-up suggestion pills, and **Common Questions** chips.

![CampusQuery Chat View](screenshots/chat-view.jpg)

### Help View
Admissions Office placeholder services and contact card.

![CampusQuery Help View](screenshots/help-view.jpg)

### Active Static Assets
- [static/images/aurelia-logo.svg](static/images/aurelia-logo.svg) — Custom vector emblem rendered in the top navigation bar.
- [static/images/campus-bg.jpg](static/images/campus-bg.jpg) — Architectural campus photograph displayed at low opacity behind the Home view.

---

## 13. Usage Instructions

1. **Home View:** Launch `http://127.0.0.1:5001`. Click **Start Chatting** to begin a fresh conversation from scratch, or select any quick-topic pill (**Admission Process**, **Available Departments**, **Fee Structure**, **Examination Details**, **Hostel Facilities**, **Placement Information**) to jump straight into an answer.
2. **Chat View:** Type natural-language questions (e.g., `"What is the attendance requirement?"`, `"How can I download my hall ticket?"`, or `"What are the fees?"`) and press `Enter`, or click **Common Questions** chips below the chat window. Follow-up suggestion pills inside assistant replies trigger contextual next questions automatically.
3. **Help View:** Click **Help** in the top navigation bar to view the **Admissions Office** services and placeholder contact card.

---

## 14. Security Considerations

- **Strict Input Validation:** `/api/chat` enforces `application/json` content types, checks that `message` is a non-empty string, validates `session_id` types, and rejects payloads exceeding `500` characters (`MAX_MESSAGE_LENGTH`) with HTTP `400`.
- **XSS Prevention in Frontend:** `script.js` renders user and assistant messages using `textContent` and escapes dynamic HTML strings via `escapeHtml()` rather than interpolating raw user input into `innerHTML`.
- **Sanitized Error Handling:** Global Flask error handlers (`400`, `404`, `405`, `500`) return structured JSON without exposing tracebacks or internal paths.
- **Zero External AI Calls:** All query matching executes locally in Python, eliminating third-party API key exposure or outbound prompt leakage.
- **Production Secret Key:** `Config.SECRET_KEY` in `config.py` is set to a development default and should be overridden via environment configuration before public hosting.

---

## 15. Future Enhancements

The following capabilities are **not yet implemented** and represent logical next steps for future iterations:

- **Authenticated Admin Portal:** Web interface to create, edit, and validate JSON intents without manual file edits.
- **Persistent Database Storage:** Optional SQLite/PostgreSQL backend for multi-worker Gunicorn session sharing and anonymized unanswered-query analytics.
- **Multilingual Alias Support:** Additional regional language patterns and transliterated campus terminology.
- **Automated Screenshot Pipeline:** Headless browser CI check to verify visual regressions and populate `screenshots/`.

---

## 16. Contribution Guidelines

Contributions that expand question coverage, improve matching precision, or strengthen test coverage are welcome:

1. Fork the repository and create a feature branch (`git checkout -b feature/add-intent-coverage`).
2. Add or update intents in the relevant `data/*.json` file following the existing schema (`intent`, `subtopic`, `keywords`, `patterns`, `response`, `suggestions`).
3. Add corresponding test cases in [tests/test_rule_engine.py](tests/test_rule_engine.py) or [tests/test_api.py](tests/test_api.py).
4. Verify the entire test suite passes before opening a pull request:
   ```bash
   .venv/bin/pytest -v
   ```

---

## 17. License

No `LICENSE` file is currently included in this repository. All rights remain with the author unless an explicit open-source license (such as MIT) is added.

---

## 18. Author Information

- **Author:** Sriram Prasath
- **GitHub Repository:** [sriramprasath1209/college-assistant-chatbot](https://github.com/sriramprasath1209/college-assistant-chatbot)
- **Project Context:** CodSoft Artificial Intelligence Internship — Project 2
