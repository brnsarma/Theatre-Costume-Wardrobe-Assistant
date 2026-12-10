# D2 – Architecture and Design

# Theatre Costume and Wardrobe Continuity Assistant

---

# 1. Introduction

This document presents the architecture and design of the Theatre Costume and Wardrobe Continuity Assistant.

Unlike traditional database applications that rely entirely on forms and direct queries, this system is designed as a **Conversational AI application** capable of understanding natural language requests, maintaining conversational context, retrieving theatre wardrobe information, and generating human-friendly responses.

The architecture combines:
- Conversational AI Components
- Dialogue Management
- Context Memory
- Database Retrieval
- Analytics and Visualization
- Multi-page Streamlit User Interface

The design focuses on creating a conversational experience rather than a simple database browser.

---

# 2. Design Goals

## DG1 – Natural Language Interaction
Allow users to communicate using conversational language.

## DG2 – Context Awareness
Maintain information across conversation turns.

## DG3 – Clarification Handling
Request missing information from users.

## DG4 – Graceful Error Recovery
Handle unsupported or incomplete inputs without crashing.

## DG5 – Modular Architecture
Separate responsibilities into independent modules.

---

# 3. System Architecture Overview

The system follows a layered architecture.

```mermaid
flowchart LR
USER[User]
CHAT[Chat Interface]
INTENT[Intent Recognition]
ENTITY[Entity Extraction]
MEMORY[Conversation Memory]
DIALOGUE[Dialogue Manager]
LOGIC[Business Logic]
DB[(SQLite Database)]
RESPONSE[Response Generator]

USER --> CHAT
CHAT --> INTENT
INTENT --> ENTITY
ENTITY --> MEMORY
MEMORY --> DIALOGUE
DIALOGUE --> LOGIC
LOGIC --> DB
DB --> LOGIC
LOGIC --> RESPONSE
RESPONSE --> CHAT
CHAT --> USER
```

---

# 4. High-Level Architecture

The system consists of six logical layers.

```mermaid
flowchart TD
Presentation
Conversation
Processing
Business
Database
Analytics

Presentation --> Conversation
Conversation --> Processing
Processing --> Business
Business --> Database
Business --> Analytics
```

## Layer Descriptions

| Layer | Responsibility |
|---------|---------------|
| Presentation Layer | Streamlit UI |
| Conversation Layer | Chat management |
| Processing Layer | Intent and entity extraction |
| Business Layer | Wardrobe operations |
| Database Layer | SQLite storage |
| Analytics Layer | Plotly dashboards |

---

# 5. Component Architecture

```mermaid
flowchart TB
UI[Streamlit UI]
ChatPage[Wardrobe Assistant Chat]
Intent
Entity
Memory
Dialogue
Assignment
Inventory
Continuity
Conflict
Alteration
Performer
Analytics
SQLite[(SQLite)]

UI --> ChatPage
ChatPage --> Intent
ChatPage --> Entity
ChatPage --> Memory
ChatPage --> Dialogue
Dialogue --> Assignment
Dialogue --> Inventory
Dialogue --> Continuity
Dialogue --> Conflict
Dialogue --> Alteration
Dialogue --> Performer
Assignment --> SQLite
Inventory --> SQLite
Continuity --> SQLite
Conflict --> SQLite
Alteration --> SQLite
Performer --> SQLite
Analytics --> SQLite
```

---

# 6. Conversational Processing Pipeline

```mermaid
flowchart LR
Input[User Input]
Intent[Intent Detection]
Entity[Entity Extraction]
Context[Context Check]
Decision[Dialogue Manager]
Retrieve[Database Retrieval]
Generate[Response Generation]
Output[Assistant Response]

Input --> Intent
Intent --> Entity
Entity --> Context
Context --> Decision
Decision --> Retrieve
Retrieve --> Generate
Generate --> Output
```

---

# 7. Intent Recognition Design

Intent recognition determines user goals using a 3-stage hybrid pipeline implemented in `modules/intent.py`:

1. **Weighted Regex & Natural-Language Rules (`score_intents`)**: Normalizes the query and evaluates `\b`-bounded regex patterns across all six domain intents using max-weight scoring.
2. **Gemini LLM Fallback (`classify_intent_with_llm`)**: If all regex rules return a score of `0`, and API keys are present, it queries the Gemini API with a JSON schema enum response.
3. **Offline Typo & Unknown Fallback (`_fuzzy_fallback`)**: Checks single-word typos via `difflib` before returning `unknown`.

## Supported Intents

| Intent | Examples |
|----------|----------|
| Assignment | `Show assignments for Emma Johnson`, `Could you tell me what Emma Johnson is wearing?` |
| Inventory | `Show missing costumes`, `Is Royal Velvet Gown available?` |
| Continuity | `Check continuity for Queen Eleanor`, `Show scene-by-scene costumes` |
| Conflict | `Check costume conflicts`, `Are any costumes double-booked?` |
| Alteration | `Show alterations for Royal Velvet Gown`, `Check repair history` |
| Performer | `Who are the performers?`, `Show all cast members` |

## Intent Flow

```mermaid
flowchart TD
Query["User Query"]
Normalize["Normalize Query"]
ScoreRegex["Score Weighted Regex Rules"]
RegexHit{"Best Score > 0?"}
LLMCheck["Gemini LLM Check (if API key set)"]
LLMHit{"Valid LLM Intent?"}
FuzzyFallback["Offline Typo Fallback (difflib)"]
Assignment["Assignment"]
Inventory["Inventory"]
Continuity["Continuity"]
Conflict["Conflict"]
Alteration["Alteration"]
Performer["Performer"]
Unknown["Unknown"]

Query --> Normalize
Normalize --> ScoreRegex
ScoreRegex --> RegexHit

RegexHit -- Yes --> Assignment
RegexHit -- Yes --> Inventory
RegexHit -- Yes --> Continuity
RegexHit -- Yes --> Conflict
RegexHit -- Yes --> Alteration
RegexHit -- Yes --> Performer

RegexHit -- No --> LLMCheck
LLMCheck --> LLMHit

LLMHit -- "Domain Intent" --> Assignment
LLMHit -- "Domain Intent" --> Inventory
LLMHit -- "Domain Intent" --> Continuity
LLMHit -- "Domain Intent" --> Conflict
LLMHit -- "Domain Intent" --> Alteration
LLMHit -- "Domain Intent" --> Performer
LLMHit -- "unknown" --> Unknown
LLMHit -- "Unavailable / Error" --> FuzzyFallback

FuzzyFallback -- "Typo Match" --> Assignment
FuzzyFallback -- "Typo Match" --> Inventory
FuzzyFallback -- "Typo Match" --> Continuity
FuzzyFallback -- "Typo Match" --> Conflict
FuzzyFallback -- "Typo Match" --> Alteration
FuzzyFallback -- "Typo Match" --> Performer
FuzzyFallback -- "No Match" --> Unknown
```

---

# 8. Entity Extraction Design

Entity extraction identifies important information from queries.

| Entity | Example |
|----------|---------|
| Performer | Emma Johnson |
| Costume | Royal Velvet Gown |
| Scene | Act I – Royal Court |

---

# 9. Conversation Memory Design

The conversation memory stores context used in later turns.

## Stored Context
```python
last_actor
last_costume
last_scene
last_intent
last_assignments
pending_action
```

---

# 10. Dialogue Manager Design

The dialogue manager controls conversation flow.

## Responsibilities
- Route requests
- Use context
- Request clarification
- Handle follow-up questions
- Recover from errors

---

# 11. Clarification Strategy

The system requests additional information when needed.

```text
User:
Show assignments

Assistant:
Please specify a performer name.
```

---

# 12. Business Logic Layer

The business layer is separated into independent modules.

```mermaid
flowchart TB
DialogueManager

AssignmentModule
InventoryModule
ContinuityModule
ConflictModule
AlterationModule
PerformerModule

DialogueManager --> AssignmentModule
DialogueManager --> InventoryModule
DialogueManager --> ContinuityModule
DialogueManager --> ConflictModule
DialogueManager --> AlterationModule
DialogueManager --> PerformerModule
```

---

# 13. Database Architecture

SQLite acts as the centralized storage system.

---

# 14. Entity Relationship Diagram

```mermaid
erDiagram
ROLES ||--o{ PERFORMERS : assigns
PERFORMERS ||--o{ ASSIGNMENTS : receives
COSTUMES ||--o{ ASSIGNMENTS : assigned
SCENES ||--o{ ASSIGNMENTS : contains
COSTUMES ||--o{ ALTERATIONS : modified

ROLES {
    int role_id
    string role_name
}

PERFORMERS {
    int performer_id
    string performer_name
    int role_id
    string size
}

COSTUMES {
    int costume_id
    string costume_name
    string category
    string status
}

SCENES {
    int scene_id
    string scene_name
}

ASSIGNMENTS {
    int assignment_id
    int performer_id
    int costume_id
    int scene_id
}

ALTERATIONS {
    int alteration_id
    int costume_id
    string alteration_type
}
```

---

# 15. Multi-Page User Interface Design

The application uses Streamlit multipage architecture.

```mermaid
flowchart TD
Home
Chat
Assignments
Inventory
Continuity
Conflicts
Alterations
Performers
InventoryLog
Analytics

Home --> Chat
Home --> Assignments
Home --> Inventory
Home --> Continuity
Home --> Conflicts
Home --> Alterations
Home --> Performers
Home --> InventoryLog
Home --> Analytics
```

---

# 16. Conclusion

The proposed architecture transforms the Theatre Costume and Wardrobe Continuity Assistant from a traditional database application into a Conversational AI system. The design integrates intent recognition, entity extraction, context memory, dialogue management, retrieval mechanisms, and response generation to provide a natural language interface for theatre wardrobe operations. The architecture fully supports the conversational requirements identified in D1 and serves as the foundation for implementation in D3.