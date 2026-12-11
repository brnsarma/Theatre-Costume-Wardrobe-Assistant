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

## 6.1 Sequence of a Single Turn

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
    Q["User query"] --> Nm["Normalize query"]
    Nm --> S["Stage 1: weighted regex scoring"]
    S --> H{"Best score > 0?"}
    H -- Yes --> R["Return highest-scoring intent<br/>(fixed priority breaks ties)"]
    H -- No --> L{"Gemini API key set?"}
    L -- Yes --> C["Stage 2: Gemini classification<br/>(JSON enum response)"]
    L -- No --> F
    C --> V{"Result?"}
    V -- "Domain intent" --> R2["Return LLM intent"]
    V -- "unknown" --> U["Return unknown"]
    V -- "Error or timeout" --> F["Stage 3: difflib typo fallback"]
    F -- "Close match" --> R3["Return matched intent"]
    F -- "No match" --> U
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

## 11.1 Dialogue State Diagram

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

# 15A. Module Dependencies and Deployment

## Module Dependencies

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

## Deployment View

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

---

# 16. Conclusion

The proposed architecture transforms the Theatre Costume and Wardrobe Continuity Assistant from a traditional database application into a Conversational AI system. The design integrates intent recognition, entity extraction, context memory, dialogue management, retrieval mechanisms, and response generation to provide a natural language interface for theatre wardrobe operations. The architecture fully supports the conversational requirements identified in D1 and serves as the foundation for implementation in D3.