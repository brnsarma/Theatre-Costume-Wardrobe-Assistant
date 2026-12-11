# 🎭 Theatre Costume and Wardrobe Continuity Assistant

A Conversational AI and wardrobe management system built with Python, Streamlit, SQLite, and Plotly to support theatre costume designers, wardrobe managers, costume assistants, stage managers, and production teams.

![Python](https://img.shields.io/badge/Python-3.13+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B.svg)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57.svg)
![Pytest](https://img.shields.io/badge/Tests-113%20passed-brightgreen.svg)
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
flowchart TB
    User["User"] --> ChatUI["Streamlit Chat UI"]
    ChatUI --> Dialogue["Dialogue Manager"]
    Dialogue --> Memory["Conversation Memory"]
    Dialogue --> Intent["Intent Engine<br/>Regex + Gemini LLM + Fuzzy"]
    Intent --> Entity["Entity Extractor /<br/>Performer Resolver"]
    Entity --> Domain["Domain Modules<br/>Assignment, Inventory, Continuity,<br/>Conflict, Alteration, Performer"]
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

### Data Model

Nine tables with enforced foreign keys and CHECK constraints (`database/schema.sql`).

```mermaid
erDiagram
    PRODUCTIONS ||--o{ ROLES : has
    PRODUCTIONS ||--o{ SCENES : contains
    ROLES |o--o{ PERFORMERS : "played by"
    PERFORMERS ||--o{ ASSIGNMENTS : receives
    COSTUMES ||--o{ ASSIGNMENTS : "assigned in"
    SCENES ||--o{ ASSIGNMENTS : "occurs in"

    PRODUCTIONS {
        int production_id PK
        string title UK
        string status
    }
    ROLES {
        int role_id PK
        int production_id FK
        string role_name
        string role_type
    }
    PERFORMERS {
        int performer_id PK
        string performer_name
        int role_id FK
        string availability_status
    }
    COSTUMES {
        int costume_id PK
        string asset_tag UK
        string costume_name
        string status
        string storage_location
    }
    SCENES {
        int scene_id PK
        int production_id FK
        int act_number
        int scene_order
        string scene_name
    }
    ASSIGNMENTS {
        int assignment_id PK
        int performer_id FK
        int costume_id FK
        int scene_id FK
        string assignment_status
    }
```

Operational tables (alterations, inventory log, continuity reviews) and the keys they reference:

```mermaid
erDiagram
    COSTUMES ||--o{ ALTERATIONS : "altered by"
    PERFORMERS |o--o{ ALTERATIONS : "fitted for"
    COSTUMES ||--o{ INVENTORY_LOG : "audited in"
    PERFORMERS ||--o{ CONTINUITY_REVIEWS : reviewed
    SCENES ||--o{ CONTINUITY_REVIEWS : reviewed
    COSTUMES |o--o{ CONTINUITY_REVIEWS : expected

    ALTERATIONS {
        int alteration_id PK
        int costume_id FK
        int performer_id FK
        string tailor_name
        string alteration_type
        string status
        float cost
    }
    INVENTORY_LOG {
        int log_id PK
        int costume_id FK
        string action_type
        string previous_status
        string new_status
        string performed_by
    }
    CONTINUITY_REVIEWS {
        int review_id PK
        int performer_id FK
        int scene_id FK
        int expected_costume_id FK
        string review_status
    }
    COSTUMES {
        int costume_id PK
        string asset_tag UK
    }
    PERFORMERS {
        int performer_id PK
        string performer_name
    }
    SCENES {
        int scene_id PK
        string scene_name
    }
```

### Sequence of One Chat Turn

```mermaid
%%{init: {'sequence': {'actorMargin': 25, 'width': 120, 'messageMargin': 30, 'wrap': true}}}%%
sequenceDiagram
    actor U as User
    participant UI as Chat page
    participant DM as Dialogue mgr
    participant M as Memory
    participant I as Intent
    participant R as Resolver
    participant DB as SQLite
    U->>UI: Show assignments for Emma Johnson
    UI->>DM: process_query()
    DM->>M: get_pending_action()
    M-->>DM: none
    DM->>I: detect_intent()
    I-->>DM: assignment
    DM->>R: resolve performer
    R->>DB: query performers, roles
    DB-->>R: rows
    R-->>DM: resolved
    DM->>DB: get assignments
    DB-->>DM: rows
    DM->>M: store actor, rows, pending action
    DM-->>UI: reply + offer scene details
    UI-->>U: render reply
```

### Dialogue State (Pending Actions)

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Classify: new query
    Classify --> NeedsName: performer missing
    Classify --> Ambiguous: several matches
    Classify --> Answer: resolved
    NeedsName --> Idle: ask for name
    Ambiguous --> Idle: ask for full name
    Answer --> AwaitingSceneDetails: assignment reply, pending action set
    Answer --> Idle: other intents
    AwaitingSceneDetails --> Idle: yes - list scenes
    AwaitingSceneDetails --> Idle: no - acknowledge
    AwaitingSceneDetails --> Classify: other text clears pending action
```

### Module Dependencies

```mermaid
flowchart LR
    app["app.py + pages"] --> dm["dialogue_manager"]
    app --> ana["analytics"]
    dm --> intent["intent"]
    dm --> mem["memory"]
    dm --> ent["entity_extractor"]
    dm --> asg["assignment"]
    dm --> inv["inventory"]
    dm --> con["continuity"]
    dm --> cfl["conflict"]
    dm --> alt["alteration"]
    asg --> db["database"]
    inv --> db
    con --> db
    cfl --> db
    alt --> db
    ana --> db
    alt --> log["logger"]
    inv --> log
    db --> sqlite[("wardrobe.db")]
```

### Deployment View

```mermaid
flowchart TB
    B["Web browser<br/>(user machine)"] <-->|"HTTP + WebSocket"| S
    subgraph Host["Application host (local)"]
        S["Streamlit server :8501"] --> P["Python modules"]
        P <--> F[("SQLite file wardrobe.db")]
        P --> L["Log files (optional)"]
    end
    P -.->|"only if API key set"| G["Gemini API (optional)"]
```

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

## 🖼️ Application Screenshots

Captured on 10 Dec 2026 from the running app (offline mode, no Gemini key).

### Home Dashboard

![Home Dashboard](screenshots/home.png)

### Chat: multi-turn conversation

![Chat: multi-turn conversation](screenshots/chat_conversation.png)

### Assignments

![Assignments](screenshots/assignment.png)

### Inventory

![Inventory](screenshots/inventory.png)

### Continuity

![Continuity](screenshots/continuity.png)

### Conflicts

![Conflicts](screenshots/conflicts.png)

### Alterations

![Alterations](screenshots/alteration.png)

### Analytics

![Analytics](screenshots/analytics.png)

### Performers

![Performers](screenshots/performers.png)

### Inventory Log

![Inventory Log](screenshots/inventory_log.png)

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
  **Latest full run (10 Dec 2026, Python 3.14.6, pytest 9.2.0):** 113 tests, **113 passed**, 0 failed, 0 errors in about 82 s.
  The run history and the fixes it prompted (test fixture, alteration module, foreign-key enforcement) are documented in [docs/D4_Testing_And_Limitations.md](docs/D4_Testing_And_Limitations.md); raw output is in [reports/pytest_report.txt](reports/pytest_report.txt).

---

## ⚠️ Limitations

- **Chat Dialogue Routing Scope**: Full status filtering (`All`, `Available`, `Missing`, `Repair`) is provided via the `2_Inventory.py` page.
- **Entity Matching**: Exact case-insensitive substring matching is used; misspelled names fall back to clarification prompts.
- **LLM Fallback**: Requires a valid API key and internet access.
- **Conflict Output**: Chat shows asset tags, scene names and performer names for each conflict; the `4_Conflicts.py` page adds filtering and detail.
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
