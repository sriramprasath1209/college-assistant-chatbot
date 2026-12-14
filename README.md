# CampusQuery — Intelligent College Assistant Chatbot

**Institution:** Aurelia Institute of Technology *(Fictional Demonstration Institution)*  
**Assistant:** CampusQuery — *Your Smart Campus Companion*  
**Motto:** *Knowledge · Innovation · Excellence*  
**Location:** Aurelia Knowledge Park, Chennai, Tamil Nadu, India *(Sample Demonstration Location)*  
**Internship:** CodSoft Artificial Intelligence Internship — Project 2

> **Demonstration Disclaimer:** Aurelia Institute of Technology is a fictional sample institution built for academic and portfolio demonstration. No sample timings, fees, contacts, policies, or descriptions in this repository represent verified real-world institutional data.

---

## 1. Project Overview

**CampusQuery** is a standalone, full-stack, rule-based conversational student-support web application built with **Python**, **Flask**, **HTML5**, **CSS3**, **Vanilla JavaScript**, and an external **JSON knowledge base**. It enables prospective students, current students, parents, and campus visitors to ask natural-language questions about college admissions, engineering departments, fees, scholarships, examinations, library services, hostels, transport, placements, events, and student support.

Unlike generative LLM wrappers, CampusQuery executes **100% locally** using deterministic text normalization, regular expressions, canonical keyword matching, pattern similarity scoring, and rule-based contextual follow-up resolution.

---

## 2. Problem Statement

Students and admission applicants frequently search across scattered PDFs, notice boards, and departmental webpages for routine campus answers such as admission documents, attendance requirements, hall ticket rules, library hours, or hostel procedures. Administrative helpdesks also face repetitive, high-volume queries during peak admission and examination periods. A structured, 24/7 conversational campus companion provides instant, consistent, and transparent answers from a single maintainable knowledge base.

---

## 3. Project Objectives

1. Build a complete end-to-end web application integrating frontend, backend REST APIs, rule engine, and external JSON data.
2. Implement a deterministic, explainable rule-based intent-matching engine in Python without relying on paid AI APIs or machine learning claims.
3. Organize institutional knowledge across **15 domain categories** plus **conversational intents** with **86 total intents** and **381 question variations**.
4. Support multi-turn contextual follow-up questions (e.g., asking about departments and following up with `"Tell me about IT."`) and polite ambiguity clarification.
5. Deliver a clean, responsive web UI (light workspace with `#0F172A` dark navy accents and `#00C2D6` cyan highlights) and automated `pytest` coverage.

---

## 4. Key Features

- **15 Domain Knowledge Categories + Conversational Intents:** Covers General Info, Admissions, Departments, Fees, Scholarships, Academics, Examinations, Library, Hostel, Transport, Campus Facilities, Placements, Student Events, Student Support, Contacts, plus Greetings, Gratitude, Farewell, Identity, and Capabilities.
- **Multi-Signal Rule-Based Intent Engine:** Combines exact normalized pattern matching, weighted keyword specificity, pattern token overlap, sequence similarity (`SequenceMatcher`), and ambiguity detection.
- **Text Normalization & Canonicalization:** Handles uppercase/lowercase differences, extra whitespace, punctuation, contractions (`what's`, `i'm`, `don't`), and domain synonyms/plurals (`admit card` → `hall ticket`, `wi-fi` → `wifi`, `mech` → `mechanical`).
- **Session-Level Follow-Up Resolution:** Resolves short contextual follow-ups across departments, hostel, transport, library, admissions, scholarships, and examinations.
- **Responsive Full-Width UI:**
  - Top navigation bar (`Home`, `Chat`, `About`, `Help`, `Ask Now`) with CampusQuery branding and status.
  - Light workspace (`#F8FAFC` / `#FFFFFF`) with `#0F172A` navy and `#00C2D6` cyan accents, Home welcome screen, 6 suggested question cards, Chat workspace with Common Questions chips, About view with live `/api/health` counts, and Help directory browsing all 15 categories.
- **Input Validation & Graceful Fallbacks:** Rejects empty or oversized requests with structured JSON errors and returns a helpful fallback or disambiguation prompt when confidence is low or tied.

---

## 5. Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |
| **Backend** | Python 3.14, Flask 3.1.3, Gunicorn |
| **Chatbot Engine** | Python `re`, `unicodedata`, `difflib.SequenceMatcher`, deterministic scoring rules |
| **Knowledge Base** | 16 modular JSON files (`data/*.json`) |
| **Testing** | Pytest 9.2.0 (`tests/test_rule_engine.py`, `tests/test_api.py`) |

---

## 6. AI Methodology & Rule-Based Chatbot Explanation

CampusQuery does **not** use generative LLMs, neural networks, or paid external AI APIs. Instead, it demonstrates classical **Rule-Based Artificial Intelligence** through a transparent pipeline:

1. **Text Preprocessing (`TextProcessor.normalize`):** Normalizes Unicode (`NFKC`), lowercases text, expands English contractions, standardizes campus abbreviations (`b.tech`, `m.tech`, `wi-fi`, `e-books`), removes punctuation, and collapses whitespace.
2. **Tokenization & Canonicalization:** Splits normalized text into tokens, removes non-informative stopwords while preserving domain terms, and maps plurals/synonyms to canonical tokens via `CANONICAL_MAP`.
3. **Follow-Up Context Resolution (`ConversationManager.resolve_followup`):** Checks session `last_category` to expand elliptical follow-ups (e.g., `"Tell me about IT"` or `"How much does it cost?"` after asking about hostel/transport).
4. **Multi-Signal Intent Scoring (`RuleEngine.match`):**
   - **Exact Pattern Match (`1.0`):** Checks if the normalized query directly matches a predefined pattern.
   - **Weighted Scoring (`0.0 – 0.98`):** Combines `0.43 * weighted_keyword_recall + 0.35 * best_pattern_similarity + 0.22 * query_precision`, plus specificity and session context bonuses.
   - **Threshold & Disambiguation:** Queries below `MATCH_THRESHOLD` (`0.36`) return a fallback message. If two domain intents score closely within `AMBIGUITY_DELTA` (`0.06`) below `AMBIGUITY_CEILING` (`0.82`), CampusQuery asks the user to clarify.

---

## 7. System Architecture

```text
+-------------------------------------------------------------------------+
|                        Frontend (HTML5 / CSS3 / JS)                     |
|  - Top Nav (Home, Chat, About, Help, Ask Now)                         |
|  - Workspace (Home Welcome, Chat UI, About View, Help Directory)       |
+------------------------------------+------------------------------------+
                                     | HTTP / JSON (fetch)
                                     v
+-------------------------------------------------------------------------+
|                       Flask REST Backend (app.py)                       |
|  POST /api/chat   POST /api/chat/reset   GET /api/categories            |
|  GET  /api/suggestions                   GET /api/health                |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                  Orchestration (ResponseHandler)                        |
|  +------------------------+      +-----------------------------------+  |
|  | ConversationManager    | ---> | TextProcessor & RuleEngine        |  |
|  | (Session State &       |      | (Normalization, Keyword Weights,  |  |
|  |  Follow-Up Rules)      |      |  Pattern Scoring, Disambiguation) |  |
|  +------------------------+      +-----------------+-----------------+  |
+----------------------------------------------------+--------------------+
                                                     |
                                                     v
+-------------------------------------------------------------------------+
|                External Knowledge Base (data/*.json)                    |
|     15 Domain Category Files + conversations.json (86 Intents / 381 Qs) |
+-------------------------------------------------------------------------+
```

---

## 8. Folder Structure

```text
College Assistant/
├── app.py                      # Flask app factory & REST API endpoints
├── config.py                   # Institutional branding & rule-engine thresholds
├── requirements.txt            # Python dependencies
├── pytest.ini                  # Pytest rootpath & test discovery config
├── Procfile                    # Gunicorn WSGI deployment entrypoint
├── README.md                   # Complete project documentation
├── .gitignore
├── chatbot/
│   ├── __init__.py
│   ├── processor.py            # Text normalization, tokenization, canonicalization
│   ├── knowledge_loader.py     # Automatic JSON loader & schema validator
│   ├── rule_engine.py          # Multi-signal intent scorer & ambiguity handler
│   ├── conversation.py         # Session context & follow-up resolution rules
│   └── response_handler.py     # End-to-end query orchestration & API formatting
├── data/
│   ├── general.json
│   ├── admissions.json
│   ├── departments.json
│   ├── fees.json
│   ├── scholarships.json
│   ├── academics.json
│   ├── examinations.json
│   ├── library.json
│   ├── hostel.json
│   ├── transport.json
│   ├── facilities.json
│   ├── placements.json
│   ├── events.json
│   ├── student_support.json
│   ├── contacts.json
│   └── conversations.json
├── templates/
│   └── index.html              # Responsive Hybrid UI template
├── static/
│   ├── css/style.css           # Responsive workspace & theme styles
│   ├── js/script.js            # Frontend state, API calls, local history
│   └── images/aurelia-logo.svg # Custom vector emblem
├── tests/
│   ├── test_rule_engine.py     # Unit & category tests for chatbot engine
│   └── test_api.py             # Integration tests for Flask endpoints
├── docs/
│   └── PROJECT_REPORT.md       # Formal PDF-ready internship report draft
└── screenshots/                # Directory for UI screenshots
```

---

## 9. Knowledge-Base Design

All institutional knowledge is stored externally in `data/*.json` and loaded automatically at startup by `KnowledgeLoader`. Each JSON file defines:

- `category` and `category_name`
- `description` and `icon`
- `is_conversational` flag
- `intents[]` containing `intent`, `subtopic`, `keywords`, `patterns`, `response`, and `suggestions`.

| # | File | Category Name | Intents |
| :-: | :--- | :--- | :-: |
| 1 | `data/general.json` | General College Information | 5 |
| 2 | `data/admissions.json` | Admissions and Enrolment | 6 |
| 3 | `data/departments.json` | Departments and Courses | 8 |
| 4 | `data/fees.json` | Fees and Payments | 6 |
| 5 | `data/scholarships.json` | Scholarships and Financial Assistance | 5 |
| 6 | `data/academics.json` | Academic Information | 5 |
| 7 | `data/examinations.json` | Examinations and Results | 6 |
| 8 | `data/library.json` | Library Facilities | 5 |
| 9 | `data/hostel.json` | Hostel and Accommodation | 5 |
| 10 | `data/transport.json` | Transportation Facilities | 5 |
| 11 | `data/facilities.json` | Campus Facilities | 5 |
| 12 | `data/placements.json` | Placements and Career Development | 5 |
| 13 | `data/events.json` | Student Activities and Events | 5 |
| 14 | `data/student_support.json` | Student Support and Grievances | 5 |
| 15 | `data/contacts.json` | Contact and General Assistance | 5 |
| 16 | `data/conversations.json` | Conversational Intents | 5 |
| — | **Total** | **15 Domain + 1 Conversational** | **86 Intents (381 Patterns)** |

---

## 10. Installation & Execution Instructions

### Prerequisites
- Python 3.10+ (tested on Python 3.14.6)

### Setup
```bash
git clone <your-repository-url>
cd "College Assistant"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run the Application
```bash
python app.py
```
Then open your browser to: `http://127.0.0.1:5001`

*(To run on a different port, set `PORT=5000 python app.py`. Production WSGI launch: `gunicorn app:app`.)*

---

## 11. API Documentation

| Endpoint | Method | Description |
| :--- | :---: | :--- |
| `/` | `GET` | Serves the CampusQuery web interface |
| `/api/chat` | `POST` | Processes `{ "message": "...", "session_id": "..." }` and returns matched intent & response |
| `/api/chat/reset` | `POST` | Resets conversation session context |
| `/api/categories` | `GET` | Returns all 15 domain categories and sample questions |
| `/api/suggestions` | `GET` | Returns welcome cards and common quick-question chips |
| `/api/health` | `GET` | Returns backend status and knowledge-base statistics |

### Example `POST /api/chat` Response
```json
{
  "success": true,
  "session_id": "4b3d8b8c-...",
  "category": "admissions",
  "category_name": "Admissions and Enrolment",
  "intent": "admission_process",
  "subtopic": "Admission Process",
  "confidence": 1.0,
  "response": "Sample Admission Process: Applicants submit an online registration through the institutional Admissions Portal...",
  "suggestions": [
    "What are the eligibility requirements?",
    "What documents are required for admission?",
    "What is the last date to apply?"
  ],
  "ambiguous": false,
  "is_fallback": false
}
```

---

## 12. Example Chatbot Interactions

1. **Admission Requirements**  
   - **User:** `"What are the admission requirements?"`  
   - **CampusQuery (`admission_eligibility`):** Explains programme-dependent requirements (10+2 Science/Mathematics for UG engineering, bachelor's degree for PG) and refers to official guidelines.
2. **Fee Variations**  
   - **User:** `"Tell me about the fee structure."` / `"How much do I need to pay?"`  
   - **CampusQuery (`tuition_fees`):** Directs the student to the official institutional fee schedule without fabricating amounts.
3. **Contextual Follow-Up**  
   - **User:** `"What departments are available?"` → **CampusQuery:** Lists CSE, IT, ECE, Mechanical, and Civil Engineering.  
   - **User:** `"Tell me about IT."` → **CampusQuery (`department_it`):** Explains the Information Technology curriculum.
4. **Unknown Query Fallback**  
   - **User:** `"What is the capital of France?"`  
   - **CampusQuery (`unknown`):** `"I'm sorry, I couldn't find a relevant answer in my knowledge base. You can ask me about admissions, courses, fees, examinations or campus facilities."`

---

## 13. Application Screenshots

Capture screenshots of the running application (`http://127.0.0.1:5001`) into `screenshots/` for portfolio presentation:
- `screenshots/home-view.png` — Welcome Screen & Popular Topics
- `screenshots/chat-view.png` — Multi-turn Conversation & Common Questions Bar
- `screenshots/about-view.png` — Rule-Based AI Methodology & Live Health Metrics
- `screenshots/mobile-view.png` — Responsive Mobile Drawer Layout

---

## 14. Testing Details

Run the automated test suite:
```bash
.venv/bin/pytest -v
```
- `tests/test_rule_engine.py`: Verifies knowledge-base completeness, all 15 domain categories, all 5 conversational intents, text normalization (uppercase, extra whitespace, punctuation, contractions), contextual follow-ups, and fallback handling on unrelated queries.
- `tests/test_api.py`: Verifies HTML rendering, `/api/health`, `/api/categories`, `/api/suggestions`, `/api/chat`, `/api/chat/reset`, input validation (400 errors), and error handlers (404, 405).
- **Latest Observed Result:** `124 passed in 0.52s`.

---

## 15. Limitations

- Relies on predefined keywords, patterns, and deterministic rules rather than statistical or generative semantic reasoning.
- Unseen phrasing lacking overlap with defined keywords/patterns will trigger the fallback prompt.
- Institutional data is purely illustrative demonstration data for a fictional college.

---

## 16. Future Enhancements

- Admin dashboard to add or edit JSON intents directly through a secured web interface.
- Multi-language campus support (e.g., English and Tamil intent aliases).
- Exportable chat transcripts and feedback rating buttons for continuous rule refinement.

---

## 17. Author Information

**Project:** CampusQuery — Intelligent College Assistant Chatbot  
**Track:** CodSoft Artificial Intelligence Internship (Project 2)  
**Author:** Sriram Prasath
