# 🎭 Theatre Costume and Wardrobe Continuity Assistant

A Conversational AI and wardrobe management system built with Python, Streamlit, SQLite, and Plotly to support theatre costume designers, wardrobe managers, costume assistants, stage managers, and production teams.

![Python](https://img.shields.io/badge/Python-3.13+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B.svg)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57.svg)
![Pytest](https://img.shields.io/badge/Tests-17%20passed-brightgreen.svg)
![License](https://img.shields.io/badge/License-Academic-lightgrey.svg)
---

## 📌 Project Purpose

Traditional theatre wardrobe management typically relies on spreadsheets, notebooks, and manual coordination, which can lead to missing costumes, continuity issues, double assignments, untracked alterations, and delays during production.

This project provides both a **Conversational AI Chat Assistant** and a **multi-page Streamlit dashboard** backed by a relational SQLite database so production staff can query assignments, verify costume continuity, monitor inventory, track alterations, detect scheduling conflicts, list performers, and explore production analytics.

---

## 👥 Team Ownership

| Student | Student ID | Planned and implemented areas |
|---|---|---|
| R N Sarma Bollapinni | 2025aa05294 | Architecture, Streamlit, Schema, Datasets, Database seeding, Intent, Inventory, Performer modules |
| Fouzan Ashraf | 2025ab05236 | Continuity implementation, Dialogue manager, Dialogue retrieval, Memory, Entity resolution  |
| Madhu Mathi B | 2024ad05229 | Assignments, Conflicts, Testing, Documentation, Conversational Assistant |
| Ganesh Kumar P | 2025aa05244 | Alterations, Analytics, Unit testing, documentation, test reports and limitations analysis |

See [docs/D5_Contributions.md](docs/D5_Contributions.md) for workflow and shared deliverable details.

---

## 🏗️ Architecture

### Request Processing Pipeline

The conversational assistant follows a layered pipeline:

`User -> Streamlit Chat UI (pages/0_Wardrobe_Assistant_Chat.py) -> Dialogue Manager (modules/dialogue_manager.py) -> Intent Engine (modules/intent.py) -> Entity Extractor / Resolver -> Conversation Memory (modules/memory.py) -> Domain Modules & SQLite Database -> Formatted Response`

```mermaid
flowchart LR
    User["User"] --> ChatUI["Streamlit Chat UI"]
    ChatUI --> Dialogue["Dialogue Manager"]
    Dialogue --> Memory["Conversation Memory"]
    Dialogue --> Intent["Intent Engine (Regex + Gemini LLM + Fuzzy)"]
    Intent --> Entity["Entity Extractor / Performer Resolver"]
    Entity --> Domain["Domain Modules (Assignment, Inventory, Continuity, Conflict, Alteration, Performer)"]
    Domain --> DB[("SQLite")]
    DB --> Domain
    Domain --> Response["Formatted Response"]
    Response --> ChatUI
```

### Key Architectural Components

1. **Presentation Layer (`app.py`, `pages/`)**: 
   - `app.py`: Home dashboard displaying live SQLite counts for performers, costumes, and scenes.
   - `pages/0_Wardrobe_Assistant_Chat.py`: Conversational chat interface.
   - Dedicated operational pages (`1_Assignments.py` through `8_Inventory_Log.py`) for interactive views.
2. **Intent Recognition (`modules/intent.py`)**:
   Uses a 3-stage hybrid pipeline across six domain intents (`alteration`, `inventory`, `conflict`, `continuity`, `assignment`, `performer`):
   - **Stage 1**: Weighted Regex Rules.
   - **Stage 2**: Gemini LLM Fallback (`classify_intent_with_llm`).
   - **Stage 3**: Offline Typo & Unknown Fallback (`_fuzzy_fallback`).
3. **Entity Extraction & Resolution**: 
   - `modules/entity_extractor.py`: Matches performer and costume names.
   - `modules/continuity.py` & `modules/assignment.py`: Resolve performer names and roles, returning ambiguity choices if multiple matches exist.
4. **Dialogue & Memory**: 
   - `ConversationMemory` tracks last actor, costume, and pending actions.
   - `_handle_performer_query()` dynamically queries the `performers` and `roles` tables to list the cast.
5. **Database Layer**: Local SQLite database (`database/wardrobe.db`).

### Technology Stack

| Layer | Technology |
|---|---|
| User Interface | Streamlit |
| Language | Python (3.13+) |
| Intent Classification | Weighted Regex + Gemini API (Optional) + `difflib` |
| Database | SQLite3 |
| Data Processing | Pandas |
| Visualization | Plotly |
| Testing | Pytest |

---

## 📋 Prerequisites

- **Python**: `3.13+`
- **SQLite3**: Bundled with Python.
- **Python Packages**: See [requirements.txt](requirements.txt).
- **Optional Gemini API Key**: Required only for out-of-pattern LLM fallback.

---

## 🛠️ Setup & Installation

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd Theatre-Costume-Wardrobe-Assistant
   ```

2. **Create and activate a virtual environment**
   - **Windows**:
     ```powershell
     python -m venv venv
     venv\Scripts\activate
     ```
   - **Linux / macOS**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables (optional)**
   Copy `.env.example` to `.env` and set `GEMINI_API_KEY` if desired.

---

## ▶️ Run Commands

1. **Generate data**:
   ```bash
   python database/seed_generator.py
   ```
2. **Create schema**:
   ```bash
   python database/create_database.py
   ```
3. **Load data**:
   ```bash
   python database/init_db.py
   ```
4. **Launch the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

---

## 💬 Expected Input / Output

### 1. Assignment Lookup + Multi-Turn Scene Confirmation
- **Input:** `Show assignments for Emma Johnson`
- **Output:** `✅ Assignments for Emma Johnson... Would you like scene details?`
- **Follow-up Input:** `yes`
- **Output:** `✅ Scene Details for Emma Johnson...`

### 2. Contextual Availability Follow-Up
- **Input:** `Is it available?`
- **Output:** `⚠ Multiple costumes were found previously. Which costume would you like me to check?`

### 3. Continuity Verification
- **Input:** `Check continuity for Emma Johnson`
- **Output:** `✅ Continuity Report for Emma Johnson...`

### 4. Performer Listing
- **Input:** `Who are the performers?`
- **Output:** `🎭 Performers in the Production\n• Emma Johnson as Queen Eleanor\n• David Miller as King Richard...`

### 5. Clarification & Error Handling
- **Input:** `Show assignments`
- **Output:** `⚠ Please specify a performer name.`

---

## 🧪 Tests

Test configuration is defined in [pytest.ini](pytest.ini).

- **Run intent recognition unit tests:**
  ```bash
  python -m pytest tests/test_intent.py
  ```
- **Run the full test suite:**
  ```bash
  python -m pytest
  ```
  **Expected Output:** `30+ passed` across the full suite.

---

## ⚠️ Limitations

- **Chat Dialogue Routing Scope**: Full status filtering (`All`, `Available`, `Missing`, `Repair`) is provided via the `2_Inventory.py` page.
- **Entity Matching**: Exact case-insensitive substring matching is used; misspelled names fall back to clarification prompts.
- **LLM Fallback**: Requires a valid API key and internet access.
- **Conflict Output**: Chat returns numeric IDs; readable names are shown on the `4_Conflicts.py` page.
- **Session-Only Memory**: Resets on page reload.
- **Local Database**: Not intended for concurrent multi-user cloud deployments.

---

## 📁 Project Structure

```text
Theatre-Costume-Wardrobe-Assistant/
├── .env.example
├── .gitignore
├── app.py
├── pytest.ini
├── README.md
├── REPORT_TEMPLATE.md
├── requirements.txt
├── database/
│   ├── check_database.py
│   ├── create_database.py
│   ├── init_db.py
│   ├── schema.sql
│   ├── seed_generator.py
│   └── wardrobe.db
├── datasets/
│   ├── alterations.csv
│   ├── assignments.csv
│   ├── costumes.csv
│   ├── performers.csv
│   └── scenes.csv
├── docs/
│   ├── D1_Problem_Definition.md
│   ├── D2_Architecture_And_Design.md
│   ├── D3_Working_Implementation.md
│   ├── D4_Testing_And_Limitations.md
│   ├── D5_Contributions.md
│   └── User_Manual.md
├── modules/
│   ├── __init__.py
│   ├── alteration.py
│   ├── analytics.py
│   ├── assignment.py
│   ├── conflict.py
│   ├── continuity.py
│   ├── database.py
│   ├── dialogue_manager.py
│   ├── entity_extractor.py
│   ├── intent.py
│   ├── inventory.py
│   ├── inventory_helper.py
│   ├── logger.py
│   ├── memory.py
│   └── response_generator.py
├── pages/
│   ├── 0_Wardrobe_Assistant_Chat.py
│   ├── 1_Assignments.py
│   ├── 2_Inventory.py
│   ├── 3_Continuity.py
│   ├── 4_Conflicts.py
│   ├── 5_Alterations.py
│   ├── 6_Analytics.py
│   ├── 7_Performers.py
│   └── 8_Inventory_Log.py
├── reports/
├── screenshots/
├── tests/
│   ├── conftest.py
│   ├── test_alteration.py
│   ├── test_assignment.py
│   ├── test_conflict.py
│   ├── test_continuity.py
│   ├── test_intent.py
│   ├── test_inventory.py
│   ├── test_logger.py
│   └── test_multiturn.py
└── transcripts/
```

---

## 📚 Documentation

| Document | Description |
|---|---|
| [docs/D1_Problem_Definition.md](docs/D1_Problem_Definition.md) | Problem statement, objectives, requirements, and conversational use cases |
| [docs/D2_Architecture_And_Design.md](docs/D2_Architecture_And_Design.md) | Architecture, dialogue manager, memory system, Mermaid diagrams, and design decisions |
| [docs/D3_Working_Implementation.md](docs/D3_Working_Implementation.md) | Database setup, implementation details, Streamlit UI, conversational pipeline, and analytics |
| [docs/D4_Testing_And_Limitations.md](docs/D4_Testing_And_Limitations.md) | Test results, conversational evaluation, transcripts, limitations, and future enhancements |
| [docs/D5_Contributions.md](docs/D5_Contributions.md) | Team contributions, branch workflow, and shared deliverables |
| [docs/User_Manual.md](docs/User_Manual.md) | End-user guide for operating the chat assistant and Streamlit pages |

---

## 🔮 Future Enhancements

- Extend `dialogue_manager.py` to support all `inventory` sub-queries.
- Fuzzy entity matching and spaCy/NER-based entity extraction.
- Persistent conversation history across sessions.
- Voice assistant integration and image-based costume recognition.
- Multi-user authentication, role management, and PostgreSQL backend.

---

## 📜 License

This project is intended for educational and academic use.
