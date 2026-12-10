# D3 – Working Implementation

# Theatre Costume and Wardrobe Continuity Assistant

---

# 1. Introduction
This document describes the implementation of the Theatre Costume and Wardrobe Continuity Assistant. The project has been implemented as a Conversational AI application capable of understanding wardrobe-related queries, maintaining dialogue context, retrieving information from a structured database, and presenting results through both conversational responses and analytical dashboards.

# 2. Implementation Objectives
1. Support natural language interaction.
2. Identify user intent and extract entities.
3. Maintain conversation context.
4. Retrieve information from SQLite.
5. Provide multi-turn conversational interaction.

---

# 3. Technology Stack

| Layer | Technology |
|---------|------------|
| Frontend | Streamlit |
| Backend | Python 3.13 |
| Database | SQLite |
| Data Processing | Pandas |
| Visualizations | Plotly |
| Testing | Pytest |
| Session State | Streamlit Session State |

---

# 4. Project Structure

```text
Theatre-Costume-Wardrobe-Assistant/

├── app.py
├── requirements.txt
├── README.md
├── pytest.ini
├── REPORT_TEMPLATE.md

├── database/
│   ├── check_database.py
│   ├── schema.sql
│   ├── create_database.py
│   ├── seed_generator.py
│   ├── init_db.py
│   └── wardrobe.db

├── datasets/
│   ├── performers.csv
│   ├── costumes.csv
│   ├── scenes.csv
│   ├── assignments.csv
│   └── alterations.csv

├── modules/
│   ├── database.py
│   ├── intent.py
│   ├── memory.py
│   ├── entity_extractor.py
│   ├── dialogue_manager.py
│   ├── response_generator.py
│   ├── assignment.py
│   ├── inventory.py
│   ├── inventory_helper.py
│   ├── continuity.py
│   ├── conflict.py
│   ├── alteration.py
│   ├── logger.py
│   └── analytics.py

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

└── docs/
```

---

# 5. Application Architecture

The implemented workflow follows a conversational pipeline.

```mermaid
flowchart LR

USER[User]
CHAT[Chat Interface]
INTENT[Intent Detection]
ENTITY[Entity Extraction]
MEMORY[Conversation Memory]
DIALOGUE[Dialogue Manager]
DATABASE[(SQLite)]
RESPONSE[Response Generator]

USER --> CHAT
CHAT --> INTENT
INTENT --> ENTITY
ENTITY --> MEMORY
MEMORY --> DIALOGUE
DIALOGUE --> DATABASE
DATABASE --> DIALOGUE
DIALOGUE --> RESPONSE
RESPONSE --> CHAT
CHAT --> USER
```

---

# 6. Intent Recognition Module

File:
```text
modules/intent.py
```

The intent engine classifies user requests.

## Supported Intents

| Intent | Example |
|----------|----------|
| Assignment | Show assignments for Emma Johnson |
| Inventory | Show missing costumes |
| Continuity | Check continuity |
| Conflict | Check costume conflicts |
| Alteration | Show alterations |
| Performer | Who are the performers? |

---

# 7. Dialogue Manager

File:
```text
modules/dialogue_manager.py
```

This module serves as the central conversation controller.

## Handling Performers
When the user asks for a list of performers, the dialogue manager uses a localized database query inside `_handle_performer_query()` to avoid circular imports. It joins the `performers` table with the `roles` table to return a formatted list of names and roles to the user.

---

# 8. Multi-Page User Interface

The application includes dedicated pages for operational functions.

## Pages

| Page | Purpose |
|--------|----------|
| Chat | Conversational Assistant |
| Assignments | Assignment lookup |
| Inventory | Inventory monitoring |
| Continuity | Continuity checks |
| Conflicts | Conflict reporting |
| Alterations | Alteration history |
| Analytics | Plotly dashboards |
| Performers | Cast and Role directory |
| Inventory Log | Costume check-in/out history |

---

# 9. Implemented Features

| Feature | Status |
|-----------|---------|
| Intent Recognition | ✅ |
| Entity Extraction | ✅ |
| Context Memory | ✅ |
| Clarification Handling | ✅ |
| Multi-turn Conversation | ✅ |
| Database Retrieval | ✅ |
| Inventory Tracking | ✅ |
| Continuity Verification | ✅ |
| Conflict Detection | ✅ |
| Alteration Tracking | ✅ |
| Performer Directory | ✅ |
| Analytics Dashboard | ✅ |
| Automated Tests | ✅ |

---

# 10. Conclusion

The Theatre Costume and Wardrobe Continuity Assistant has been successfully implemented as a Conversational AI application. The system integrates intent recognition, entity extraction, context memory, dialogue management, database retrieval, analytics dashboards, and automated testing within a modular architecture. The implementation demonstrates how conversational interfaces can improve theatre wardrobe operations by enabling users to access information naturally while maintaining context across interactions.