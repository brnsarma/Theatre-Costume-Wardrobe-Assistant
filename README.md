# 🎭 Theatre Costume and Wardrobe Continuity Assistant

## Project Purpose
Traditional wardrobe management relies on spreadsheets and manual coordination, leading to missing costumes, continuity issues, and untracked alterations. This project introduces a Conversational AI assistant that allows users to interact with wardrobe data using natural language.

## Team Ownership
| Student | Student ID | Planned and implemented areas |
|---|---|---|
| R N Sarma Bollapinni | 2025aa05294 | Architecture, Streamlit, Schema, Datasets, Assignment and Inventory modules |
| Fouzan Ashraf | 2025ab05236 | Continuity implemenetation, Dialogue routing, Memory, Entity resolution,  |
| Madhu Mathi B | 2024ad05229 | Analytics dashboard, conflict, Assignments, Conversational Assistant |
| Ganesh Kumar P | 2025aa05244 | Unit testing, documentation, test reports and limitations analysis |

## Architecture
The system follows a layered architecture:
`User -> Streamlit Chat UI -> Intent Engine -> Entity Extractor -> Memory Manager -> Dialogue Manager -> SQLite Database -> Response Generator`

## Prerequisites
- Python 3.13+
- Streamlit, Pandas, Plotly, Pytest (See `requirements.txt`)
- SQLite3

## Setup & Installation
1. Clone the repository: `git clone <repo-url>`
2. Create and activate a virtual environment:
   - Windows: `python -m venv venv` then `venv\Scripts\activate`
   - Linux/Mac: `python3 -m venv venv` then `source venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Configure Environment: Set `GEMINI_API_KEY` in `.env` (already excluded via `.gitignore`) to enable Gemini LLM fallback when regex rules do not match; local rule-based intent detection and SQLite run without an API key.

## Run Commands
1. Generate Data: `python database/seed_generator.py`
2. Create Database: `python database/create_database.py`
3. Load Data: `python database/init_db.py`
4. Run Application: `streamlit run app.py`

## Expected Input/Output
- **Input:** "Show assignments for Emma Johnson"
- **Output:** "✅ Assignments for Emma Johnson\n\n• Royal Velvet Gown\n\n• Queen's Diamond Tiara\n\nWould you like scene details?"
- **Input:** "yes"
- **Output:** "✅ Scene Details for Emma Johnson\n\n• Act I - Royal Court → Royal Velvet Gown\n\n• Act II - Royal Chambers → Royal Velvet Gown"

## Tests
Run the intent unit tests:
`python -m pytest tests/test_intent.py`
*Expected Output: 17 passed*

Run the full test suite (alteration, analytics, logger and all other modules):
`python -m pytest`

Tests that write data use a temporary SQLite database (see `tests/conftest.py`), so `database/wardrobe.db` is never modified.

## Logging
All modules log through `modules/logger.py` (namespace `wardrobe.*`) to the console and to a rotating file at `logs/wardrobe.log`.
Configure it with environment variables (see `.env.example`):

| Variable | Default | Meaning |
|---|---|---|
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL` |
| `LOG_TO_FILE` | `true` | Set to `false` for console-only logging |
| `LOG_DIR` | `logs` | Folder for log files |

## Limitations
- Hybrid intent recognition relies on weighted regex rules locally and requires a configured `GEMINI_API_KEY` (plus network access) for out-of-pattern LLM fallback.
- Session-only memory (context resets on page refresh).
- Local SQLite database (not designed for multi-user concurrent cloud deployment).


A Conversational AI system designed to support theatre costume designers, wardrobe managers, costume assistants, stage managers, and production teams through natural language interaction.

The assistant enables users to ask wardrobe-related questions, retrieve costume information, verify continuity, track alterations, detect conflicts, and monitor inventory through an intelligent conversational interface.

---

# 📌 Project Overview

Traditional wardrobe management typically relies on spreadsheets, notebooks, and manual coordination, which can lead to:

- Missing costumes
- Continuity issues
- Double assignments
- Untracked alterations
- Delays during production

This project introduces a Conversational AI assistant that allows users to interact with wardrobe data using natural language.

Example:

```text
User:
Show assignments for Emma Johnson

Assistant:
✅ Assignments for Emma Johnson

• Royal Velvet Gown
• Queen's Diamond Tiara
```

---

# 🤖 Conversational AI Features

The system is designed around a conversational workflow.

## Intent Recognition

Uses a 3-stage hybrid pipeline in `modules/intent.py`:

1. **Weighted Regex & Natural-Language Rules (`score_intents`)**: Matches normalized queries against word-boundary (`\b`) patterns with disambiguation weights across all five intents (`assignment`, `inventory`, `conflict`, `continuity`, `alteration`).
2. **Gemini LLM Fallback (`classify_intent_with_llm`)**: When all regex rules fail (`score == 0`), queries the Gemini `generateContent` API (`gemini-flash-latest` by default, or `GEMINI_MODEL`) using `GEMINI_API_KEY` / `GOOGLE_API_KEY` from environment variables, `.env`, or Streamlit secrets with strict JSON enum output.
3. **Offline Typo & Unknown Fallback (`_fuzzy_fallback`)**: If no API key is set or the LLM call fails, recovers single-word typos via `difflib` or returns `unknown`.

Understands varied conversational requests such as:

```text
Show assignments for Emma Johnson
Could you tell me what Emma Johnson is wearing?

Show missing costumes
Which costumes need repair?

Check continuity for Queen Eleanor
What is David Miller's costume timeline across scenes?

Show alterations for Royal Velvet Gown
Check repair history for Royal Velvet Gown

Check costume conflicts
Are any costumes double-booked?
```

---

## Entity Extraction

Extracts important entities from natural language.

Example:

```text
Show assignments for Emma Johnson
```

Extracted:

```text
Performer:
Emma Johnson
```

---

## Context Memory

Supports multi-turn conversations.

Example:

```text
User:
Show assignments for Emma Johnson

Assistant:
Royal Velvet Gown
Queen's Diamond Tiara

User:
Is it available?
```

Assistant remembers the previous conversation context.

---

## Clarification Questions

Requests additional information when needed.

Example:

```text
User:
Show assignments

Assistant:
Please specify a performer name.
```

---

## Graceful Error Recovery

Handles incomplete or invalid requests.

Example:

```text
User:
Show assignments for Actor999

Assistant:
No assignments found for Actor999.
```

---

# 🎯 Core Features

## Conversational Assistant

- Natural language interaction
- Intent recognition
- Entity extraction
- Context memory
- Clarification handling
- Multi-turn conversations

---

## Assignment Management

- Performer assignments
- Costume-to-scene mapping
- Wardrobe lookup

---

## Inventory Management

- Available costumes
- Missing costumes
- Repair tracking
- Storage locations

---

## Continuity Verification

- Scene continuity analysis
- Costume consistency checking
- Production readiness support

---

## Alteration Tracking

- Tailoring history
- Repair records
- Modification tracking

---

## Conflict Detection

- Duplicate assignments
- Resource conflicts
- Scheduling issues

---

## Analytics Dashboard

Interactive visualizations using Plotly:

- Costume status distribution
- Assignment statistics
- Performer workload
- Alteration trends
- Costume category analysis

---

# 🏗️ System Architecture

```mermaid
flowchart LR

User

ChatUI

Intent

Entity

Memory

Dialogue

Database

Response

User --> ChatUI

ChatUI --> Intent

Intent --> Entity

Entity --> Memory

Memory --> Dialogue

Dialogue --> Database

Database --> Response

Response --> ChatUI

ChatUI --> User
```

---

# 🛠️ Technology Stack

| Layer | Technology |
|---------|----------|
| User Interface | Streamlit |
| Conversational Layer | Python |
| Intent Classification | Weighted Regex Rules + Gemini API (Fallback) |
| Database | SQLite |
| Data Processing | Pandas |
| Visualization | Plotly |
| Testing | Pytest |
| Context Memory | Streamlit Session State |

---

# 📁 Project Structure

```text
Theatre-Costume-Wardrobe-Assistant/

├── .env (git-ignored; stores GEMINI_API_KEY)
├── .gitignore
├── app.py
├── requirements.txt

├── database/
│   ├── schema.sql
│   ├── create_database.py
│   ├── seed_generator.py
│   ├── init_db.py
│   └── wardrobe.db

├── datasets/

├── modules/
│   ├── intent.py
│   ├── entity_extractor.py
│   ├── memory.py
│   ├── dialogue_manager.py
│   ├── response_generator.py
│   ├── assignment.py
│   ├── inventory.py
│   ├── continuity.py
│   ├── conflict.py
│   ├── alteration.py
│   └── analytics.py

├── pages/
│   ├── 0_Wardrobe_Assistant_Chat.py
│   ├── 1_Assignments.py
│   ├── 2_Inventory.py
│   ├── 3_Continuity.py
│   ├── 4_Conflicts.py
│   ├── 5_Alterations.py
│   └── 6_Analytics.py

├── tests/

└── docs/
```

---

# 📚 Documentation

| Document | Description |
|-----------|-------------|
| docs/D1_Problem_Definition.md | Problem statement, objectives, requirements, and conversational use cases |
| docs/D2_Architecture_And_Design.md | Architecture, dialogue manager, memory system, Mermaid diagrams, and design decisions |
| docs/D3_Working_Implementation.md | Database setup, implementation details, Streamlit UI, conversational pipeline, and analytics |
| docs/D4_Testing_And_Limitations.md | Test results, conversational evaluation, transcripts, limitations, and future enhancements |

---

# 🚀 Installation

## Create Virtual Environment

### Windows

```bash
python -m venv venv

venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv

source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🗄️ Generate Data and Initialize Database

## Generate Theatre Dataset

```bash
python database/seed_generator.py
```

## Create Database Schema

```bash
python database/create_database.py
```

## Load Data

```bash
python database/init_db.py
```

---

# ▶️ Run Application

```bash
streamlit run app.py
```

Application opens at:

```text
http://localhost:8501
```

---

# 🧪 Run Test Suite

```bash
python -m pytest tests/test_intent.py
```

Expected Output:

```text
====================

17 passed

====================
```

Or run the full test directory with `python -m pytest`.

---

# 💬 Sample Conversations

## Assignment Retrieval

```text
User:
Show assignments for Emma Johnson

Assistant:
✅ Assignments for Emma Johnson

• Royal Velvet Gown
• Queen's Diamond Tiara
```

---

## Continuity Verification

```text
User:
Check continuity for Emma Johnson

Assistant:
✅ Continuity Report

Act I - Royal Court
→ Royal Velvet Gown

Act II - Royal Chambers
→ Royal Velvet Gown
```

---

## Multi-Turn Context

```text
User:
Show assignments for Emma Johnson

Assistant:
Royal Velvet Gown
Queen's Diamond Tiara

User:
Is it available?

Assistant:
Which costume would you like me to check?
```

---

# ✅ Features Implemented

| Feature | Status |
|----------|-----------|
| Intent Recognition | ✅ |
| Entity Extraction | ✅ |
| Dialogue Management | ✅ |
| Context Memory | ✅ |
| Clarification Questions | ✅ |
| Multi-turn Conversations | ✅ |
| Assignment Retrieval | ✅ |
| Inventory Monitoring | ✅ |
| Continuity Verification | ✅ |
| Conflict Detection | ✅ |
| Alteration Tracking | ✅ |
| Plotly Analytics | ✅ |
| Automated Testing | ✅ |

---

# ⚠ Current Limitations

- LLM fallback for out-of-pattern intent classification requires `GEMINI_API_KEY` in `.env` and network access (falls back to offline regex and typo rules otherwise)
- Exact entity matching
- Session-only memory
- SQLite-based deployment
- No voice interaction
- No image-based costume recognition

---

# 🔮 Future Enhancements

- spaCy-based NLP
- LLM-powered dialogue manager
- Fuzzy entity matching
- Voice assistant
- Costume image recognition using DeepFashion2
- Cloud deployment
- Authentication and role management
- PostgreSQL backend

---

# 👨‍🎓 Academic Project

**Project Title:** Theatre Costume and Wardrobe Continuity Assistant

**Category:** Conversational AI System Design and Core Implementation

**Focus Areas:**

- Intent Recognition
- Entity Extraction
- Context Management
- Dialogue Management
- Retrieval-Augmented Responses
- Conversational User Experience

---

# 📜 License

This project is intended for educational and academic use.
