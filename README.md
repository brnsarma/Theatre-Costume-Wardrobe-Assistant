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

## 📌 Project Purpose

Traditional theatre wardrobe management typically relies on spreadsheets, notebooks, and manual coordination, which can lead to:

- Missing or unaccounted costumes
- Scene-to-scene continuity errors
- Double-booked costume assignments in the same scene
- Untracked tailoring and repair alterations
- Production delays during rehearsals and performances

This project provides both a **Conversational AI Chat Assistant** and a **multi-page Streamlit dashboard** backed by a relational SQLite database so production staff can query assignments, verify costume continuity, monitor inventory, track alterations, detect scheduling conflicts, and explore production analytics.

---

## 👥 Team Ownership

| Student | Student ID | Planned and Implemented Areas |
|---|---|---|
| R N Sarma Bollapinni | 2025aa05294 | Architecture, Streamlit, Schema, Datasets, Assignment and Inventory modules |
| Fouzan Ashraf | 2025ab05236 | Continuity implementation, Dialogue routing, Memory, Entity resolution |
| Madhu Mathi B | 2024ad05229 | Analytics dashboard, Conflict, Assignments, Conversational Assistant |
| Ganesh Kumar P | 2025aa05244 | Unit testing, documentation, test reports and limitations analysis |

See [docs/D5_Contributions.md](docs/D5_Contributions.md) for workflow and shared deliverable details.

---

## 🏗️ Architecture

### Request Processing Pipeline

The conversational assistant follows a layered pipeline:

`User -> Streamlit Chat UI (pages/0_Wardrobe_Assistant_Chat.py) -> Dialogue Manager (modules/dialogue_manager.py) -> Intent Engine (modules/intent.py) -> Entity Extractor / Resolver (modules/entity_extractor.py, modules/continuity.py) -> Conversation Memory (modules/memory.py) -> Domain Modules & SQLite Database (database/wardrobe.db) -> Formatted Response`

```mermaid
flowchart LR
    User["User"] --> ChatUI["Streamlit Chat UI"]
    ChatUI --> Dialogue["Dialogue Manager"]
    Dialogue --> Memory["Conversation Memory"]
    Dialogue --> Intent["Intent Engine (Regex + Gemini LLM + Fuzzy)"]
    Intent --> Entity["Entity Extractor / Performer Resolver"]
    Entity --> Domain["Domain Modules (Assignment, Inventory, Continuity, Conflict, Alteration)"]
    Domain --> DB[("SQLite (database/wardrobe.db)")]
    DB --> Domain
    Domain --> Response["Formatted Response"]
    Response --> ChatUI
    ChatUI --> User
```

### Key Architectural Components

1. **Presentation Layer (`app.py`, `pages/`)**:
   - `app.py`: Home dashboard displaying live SQLite counts for performers, costumes, and scenes.
   - `pages/0_Wardrobe_Assistant_Chat.py`: Conversational chat interface persisting `messages` and `ConversationMemory` in `st.session_state`.
   - `pages/1_Assignments.py`, `pages/2_Inventory.py`, `pages/3_Continuity.py`, `pages/4_Conflicts.py`, `pages/5_Alterations.py`, `pages/6_Analytics.py`: Dedicated interactive views for each wardrobe workflow.
2. **Intent Recognition (`modules/intent.py`)**:
   Uses a 3-stage hybrid pipeline across five domain intents (`alteration`, `inventory`, `conflict`, `continuity`, `assignment`) plus `unknown`:
   - **Stage 1 — Weighted Regex Rules (`score_intents`)**: Matches normalized queries against word-boundary (`\b`) patterns with disambiguation weights (e.g., `"repair history"` → `alteration` vs. `"need repair"` → `inventory`; `"across scenes"` → `continuity` vs. `"wear"` → `assignment`).
   - **Stage 2 — Gemini LLM Fallback (`classify_intent_with_llm`)**: When all regex rules return `0`, queries the Gemini `generateContent` REST API (`gemini-3.6-flash` by default, overridable via `GEMINI_MODEL`) using `GEMINI_API_KEY` or `GOOGLE_API_KEY` from environment variables, `.env`, or `.streamlit/secrets.toml` with strict JSON enum output.
   - **Stage 3 — Offline Typo & Unknown Fallback (`_fuzzy_fallback`)**: If no API key is configured or the LLM call fails, recovers single-word typos via `difflib.get_close_matches` (filtering out negation-prefix mismatches like `"unassigned"`) or returns `unknown`.
3. **Entity Extraction & Resolution**:
   - `modules/entity_extractor.py` (`extract_actor`, `extract_costume`): Case-insensitive substring matching against `performers.performer_name` and `costumes.costume_name` (used by assignment and alteration chat flows).
   - `modules/continuity.py` (`resolve_performer`) & `modules/assignment.py` (`resolve_performer`): Case- and punctuation-insensitive resolution supporting full performer names, character/role names (e.g., `Queen Eleanor`), and unique partial tokens, returning `ambiguous` with candidate choices when multiple performers match (e.g., `Emma`).
4. **Dialogue & Memory (`modules/dialogue_manager.py`, `modules/memory.py`)**:
   - `ConversationMemory` tracks `last_actor`, `last_costume`, `last_scene`, `last_intent`, `last_assignments`, and `pending_action`.
   - Handles pending confirmations (e.g., replying `"yes"` after an assignment query to view scene-by-scene details) and contextual availability follow-ups (`"Is it available?"`).
5. **Database Layer (`database/schema.sql`, `modules/database.py`)**:
   - Local SQLite database (`database/wardrobe.db`) with tables `performers`, `costumes`, `scenes`, `assignments`, `alterations`, and `inventory_log`.

### Technology Stack

| Layer | Technology |
|---|---|
| User Interface | Streamlit (`1.68.0`) |
| Language | Python (`3.13+`) |
| Intent Classification | Weighted Regex Rules + Gemini REST API (Optional Fallback) + `difflib` |
| Database | SQLite3 |
| Data Processing | Pandas (`3.1.2`) |
| Visualization | Plotly (`7.2.0`) |
| Testing | Pytest (`9.2.0`) |
| Context Memory | Streamlit Session State (`ConversationMemory`) |

---

## 📋 Prerequisites

- **Python**: `3.13+` (verified on Python `3.13.17`)
- **SQLite3**: Bundled with Python's standard library (`sqlite3`)
- **Python Packages**: Listed in [requirements.txt](requirements.txt) (including `streamlit`, `pandas`, `plotly`, `pytest`, `requests`, `Faker`)
- **Optional Gemini API Key**: Required only if you want out-of-pattern queries to use the Gemini LLM fallback in `modules/intent.py`. Local rule-based intent classification, offline typo fallback, and all SQLite features work without an API key or internet access.

---

## 🛠️ Setup & Installation

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd Theatre-Costume-Wardrobe-Assistant
   ```

2. **Create and activate a virtual environment**
   - **Windows (PowerShell / CMD)**:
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
   Copy `.env.example` to `.env` (already excluded in `.gitignore`) and set `GEMINI_API_KEY` if you want LLM intent fallback enabled:
   ```bash
   cp .env.example .env
   ```
   Supported environment variables in `modules/intent.py`:
   - `GEMINI_API_KEY` (or `GOOGLE_API_KEY`): API key for Gemini `generateContent`
   - `GEMINI_MODEL`: Optional model override (defaults to `gemini-3.6-flash`)

---

## ▶️ Run Commands

Run these commands from the project root with your virtual environment activated:

1. **Generate synthetic theatre datasets** (writes CSV files to `datasets/`):
   ```bash
   python database/seed_generator.py
   ```
2. **Create the SQLite database schema** (creates/resets tables in `database/wardrobe.db`):
   ```bash
   python database/create_database.py
   ```
3. **Load CSV datasets into SQLite**:
   ```bash
   python database/init_db.py
   ```
4. **Verify database tables (optional)**:
   ```bash
   python database/check_database.py
   ```
5. **Launch the Streamlit application**:
   ```bash
   streamlit run app.py
   ```
   The application opens in your browser at:
   ```text
   http://localhost:8501
   ```

---

## 💬 Expected Input / Output

Examples verified against `process_query` in `modules/dialogue_manager.py` using the seeded dataset:

### 1. Assignment Lookup + Multi-Turn Scene Confirmation
- **Input:** `Show assignments for Emma Johnson`
- **Output:**
  ```text
  ✅ Assignments for Emma Johnson

  • Royal Velvet Gown

  • Queen's Diamond Tiara


  Would you like scene details?
  ```
- **Follow-up Input:** `yes`
- **Output:**
  ```text
  ✅ Scene Details for Emma Johnson

  • Act I - Royal Court → Royal Velvet Gown

  • Act II - Secret Council → Royal Velvet Gown

  • Act II - Royal Chambers → Royal Velvet Gown

  • Finale - Coronation Ceremony → Royal Velvet Gown

  • Finale - Coronation Ceremony → Queen's Diamond Tiara
  ```

### 2. Contextual Availability Follow-Up
- **Input (after querying Emma Johnson's assignments):** `Is it available?`
- **Output (when multiple costumes were returned):**
  ```text
  ⚠ Multiple costumes were found previously.

  Which costume would you like me to check?

  • Royal Velvet Gown

  • Queen's Diamond Tiara
  ```
  *(When only 1 costume was returned in the previous assignment query, it directly returns its status and storage location.)*

### 3. Continuity Verification (by Performer or Role)
- **Input:** `Check continuity for Emma Johnson` *(or `Check continuity for Queen Eleanor`)*
- **Output:**
  ```text
  ✅ Continuity Report for Emma Johnson

  • Act I - Royal Court → Royal Velvet Gown (inventory: Available)

  • Act II - Secret Council → Royal Velvet Gown (inventory: Available)

  • Act II - Royal Chambers → Royal Velvet Gown (inventory: Available)

  • Finale - Coronation Ceremony → Queen's Diamond Tiara (inventory: Available)

  • Finale - Coronation Ceremony → Royal Velvet Gown (inventory: Available)

  ℹ 2 different costumes are assigned. Review the changes against the script; a costume change is not automatically a continuity error.

  ✅ All assigned costumes are marked Available in inventory.
  ```

### 4. Missing Costumes Inventory Query
- **Input:** `Show missing costumes`
- **Output:**
  ```text
  ⚠ Missing Costumes

  • Ceremonial Boots

  • Crimson Noble Dress

  • King's Ceremonial Robe
  ```

### 5. Alteration History
- **Input:** `Show alterations for Royal Velvet Gown`
- **Output:**
  ```text
  ✅ Alteration History

  Date: 2026-04-13
  Tailor: Rebecca Moore
  Type: Size Adjustment
  Notes: Completed alteration #20
  ```

### 6. Conflict Detection
- **Input:** `Check costume conflicts`
- **Output:**
  ```text
  ⚠ Conflicts Detected

  Costume 16 in Scene 2 assigned 2 times

  Costume 16 in Scene 5 assigned 2 times
  ...
  ```
  *(Note: The `4_Conflicts.py` Streamlit page resolves and displays full costume and scene names.)*

### 7. Clarification & Error Handling
- **Input:** `Show assignments` *(or an unlisted performer name such as `Show assignments for Actor999`)*
  - **Output:** `⚠ Please specify a performer name.`
- **Input:** `Check continuity`
  - **Output:** `⚠ Which performer or character should I check? Please provide a name or role.`
- **Input (ambiguous partial name in continuity):** `Check continuity for Emma` *(when multiple performers share `Emma`)*
  - **Output:** `⚠ I found more than one match: ... Please specify the performer's full name.`
- **Input:** Unsupported query (e.g., `hello`)
  - **Output:**
    ```text
    I didn't understand that request.

    Examples:
    • Show assignments for Emma Johnson
    • Show missing costumes
    • Check continuity for Emma Johnson
    • Show alterations for Royal Velvet Gown
    ```

---

## 🧪 Tests

Test configuration is defined in [pytest.ini](pytest.ini) (`testpaths = tests`, `addopts = -v`).

- **Run intent recognition unit tests:**
  ```bash
  python -m pytest tests/test_intent.py
  ```
  **Expected Output:** `17 passed` (covers weighted regex rules, disambiguation boundaries, typo fallback, `.env` loading, and mocked Gemini API fallback/error handling).

- **Run the full test suite:**
  ```bash
  python -m pytest
  ```
  **Expected Output:** `30 passed` across 7 test files:
  - [tests/test_alteration.py](tests/test_alteration.py) (`1` test)
  - [tests/test_assignment.py](tests/test_assignment.py) (`2` tests)
  - [tests/test_conflict.py](tests/test_conflict.py) (`1` test)
  - [tests/test_continuity.py](tests/test_continuity.py) (`7` tests — uses an isolated temporary SQLite fixture)
  - [tests/test_intent.py](tests/test_intent.py) (`17` tests — offline and mocked LLM tests)
  - [tests/test_inventory.py](tests/test_inventory.py) (`1` test)
  - [tests/test_multiturn.py](tests/test_multiturn.py) (`1` test)

---

## ⚠️ Limitations

- **Chat Dialogue Routing Scope**: While `modules/intent.py` classifies broad `inventory` phrasings (such as `"Which costumes need repair?"` or `"Where is Royal Velvet Gown stored?"`), `modules/dialogue_manager.py` currently routes chat inventory queries only for `"missing costume(s)"` and follow-up `"is it available"` / `"available"` checks; full status filtering (`All`, `Available`, `Missing`, `Repair`) is provided via the `2_Inventory.py` Streamlit page.
- **Entity Matching Differences**: `modules/entity_extractor.py` (used for assignment and alteration chat queries) performs exact case-insensitive substring matching against stored names, so misspelled names or unrecognized performers fall back to a prompt asking for a performer/costume name. Partial-name and role-name resolution with ambiguity clarification is currently implemented in `modules/continuity.py` (`resolve_performer`) for continuity checks.
- **LLM Fallback Dependency**: Out-of-pattern intent classification requires a valid `GEMINI_API_KEY` (or `GOOGLE_API_KEY`) and outbound network access to Google's Gemini endpoint; offline mode relies solely on weighted regex rules and single-word `difflib` typo matching.
- **Conflict Output IDs in Chat**: In chat responses, `modules/conflict.py` returns numeric `costume_id` and `scene_id` values; human-readable costume and scene names are shown on the `4_Conflicts.py` page.
- **Session-Only Memory**: `ConversationMemory` lives in `st.session_state` and resets on page reload or browser session restart.
- **Local Single-User Database**: Uses a local SQLite file (`database/wardrobe.db`), which is intended for academic/prototype use rather than concurrent multi-user cloud deployments.
- **Text-Only Interface**: No voice input/output or image-based costume recognition.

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
│   ├── memory.py
│   └── response_generator.py
├── pages/
│   ├── 0_Wardrobe_Assistant_Chat.py
│   ├── 1_Assignments.py
│   ├── 2_Inventory.py
│   ├── 3_Continuity.py
│   ├── 4_Conflicts.py
│   ├── 5_Alterations.py
│   └── 6_Analytics.py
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

- Extend `dialogue_manager.py` to support all `inventory` sub-queries (repair status, storage locations, availability by costume name) and resolve performer/costume aliases uniformly across intents
- Fuzzy entity matching and spaCy/NER-based entity extraction
- Persistent conversation history across sessions
- Voice assistant integration and image-based costume recognition
- Multi-user authentication, role management, and PostgreSQL backend for production deployment

---

## 📜 License

This project is intended for educational and academic use.
