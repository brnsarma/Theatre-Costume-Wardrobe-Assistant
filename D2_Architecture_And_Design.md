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

The architecture was designed around the following objectives:

## DG1 – Natural Language Interaction

Allow users to communicate using conversational language.

Example:

```text
Show Emma Johnson's costumes
```

---

## DG2 – Context Awareness

Maintain information across conversation turns.

Example:

```text
User:
Show Emma Johnson assignments

Assistant:
Found 2 costumes.

User:
Is it available?
```

The assistant should remember the previously discussed costume.

---

## DG3 – Clarification Handling

Request missing information from users.

Example:

```text
User:
Show continuity

Assistant:
Please specify a performer name.
```

---

## DG4 – Graceful Error Recovery

Handle unsupported or incomplete inputs without crashing.

---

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

---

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

Assignment --> SQLite
Inventory --> SQLite
Continuity --> SQLite
Conflict --> SQLite
Alteration --> SQLite
Analytics --> SQLite
```

---

# 6. Conversational Processing Pipeline

The conversational engine processes user requests using multiple stages.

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

1. **Weighted Regex & Natural-Language Rules (`score_intents`)**: Normalizes the query and evaluates `\b`-bounded regex patterns across all five domain intents using max-weight scoring per intent so overlapping sub-patterns do not double-count a single cue and competing cues resolve cleanly (e.g., `"repair history"` → `alteration` vs. `"need repair"` → `inventory`; `"across scenes"` → `continuity` vs. `"wear"` → `assignment`).
2. **Gemini LLM Fallback (`classify_intent_with_llm`)**: If all regex rules return a score of `0`, and `GEMINI_API_KEY` or `GOOGLE_API_KEY` is available (from environment variables, `.env`, or Streamlit secrets), sends the query to the Gemini `generateContent` REST endpoint (`gemini-flash-latest` by default, overridable via `GEMINI_MODEL`) with a JSON schema enum response (`assignment`, `inventory`, `conflict`, `continuity`, `alteration`, `unknown`).
3. **Offline Typo & Unknown Fallback (`_fuzzy_fallback`)**: When no API key is configured or the LLM request fails/times out, checks single-word typos via `difflib.get_close_matches` (filtering out negation-prefix mismatches such as `"unassigned"`) before returning `unknown`.

---

## Supported Intents

| Intent | Examples |
|----------|----------|
| Assignment | `Show assignments for Emma Johnson`, `Could you tell me what Emma Johnson is wearing?`, `Who wears Royal Velvet Gown?` |
| Inventory | `Show missing costumes`, `Is Royal Velvet Gown available?`, `Which costumes need repair?` |
| Continuity | `Check continuity for Queen Eleanor`, `Show scene-by-scene costumes for Emma Johnson` |
| Conflict | `Check costume conflicts`, `Are any costumes double-booked?` |
| Alteration | `Show alterations for Royal Velvet Gown`, `Check repair history for Royal Velvet Gown` |

---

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
Unknown["Unknown"]

Query --> Normalize
Normalize --> ScoreRegex
ScoreRegex --> RegexHit

RegexHit -- Yes --> Assignment
RegexHit -- Yes --> Inventory
RegexHit -- Yes --> Continuity
RegexHit -- Yes --> Conflict
RegexHit -- Yes --> Alteration

RegexHit -- No --> LLMCheck
LLMCheck --> LLMHit

LLMHit -- "Domain Intent" --> Assignment
LLMHit -- "Domain Intent" --> Inventory
LLMHit -- "Domain Intent" --> Continuity
LLMHit -- "Domain Intent" --> Conflict
LLMHit -- "Domain Intent" --> Alteration
LLMHit -- "unknown" --> Unknown
LLMHit -- "Unavailable / Error" --> FuzzyFallback

FuzzyFallback -- "Typo Match" --> Assignment
FuzzyFallback -- "Typo Match" --> Inventory
FuzzyFallback -- "Typo Match" --> Continuity
FuzzyFallback -- "Typo Match" --> Conflict
FuzzyFallback -- "Typo Match" --> Alteration
FuzzyFallback -- "No Match" --> Unknown
```

---

# 8. Entity Extraction Design

Entity extraction identifies important information from queries.

Example:

```text
Show assignments for Emma Johnson
```

Extracted:

```text
Actor:
Emma Johnson
```

---

## Entity Types

| Entity | Example |
|----------|---------|
| Performer | Emma Johnson |
| Costume | Royal Velvet Gown |
| Scene | Act I – Royal Court |

---

## Entity Extraction Flow

```mermaid
flowchart LR

Query

DatabaseEntities

Matching

ExtractedEntity

Query --> Matching

DatabaseEntities --> Matching

Matching --> ExtractedEntity
```

---

# 9. Conversation Memory Design

The conversation memory stores context used in later turns.

---

## Stored Context

```python
last_actor

last_costume

last_scene

last_intent

last_assignments
```

---

## Context Workflow

```mermaid
stateDiagram-v2

[*] --> Empty

Empty --> ActorStored

ActorStored --> CostumeStored

CostumeStored --> ClarificationRequested

ClarificationRequested --> ResponseGenerated

ResponseGenerated --> ActorStored
```

---

## Example

```text
User:
Show Emma Johnson assignments

Assistant:
Royal Velvet Gown
Queen's Diamond Tiara
```

Stored:

```text
Actor:
Emma Johnson

Costumes:
Royal Velvet Gown
Queen's Diamond Tiara
```

---

# 10. Dialogue Manager Design

The dialogue manager controls conversation flow.

```mermaid
flowchart TD

UserInput

Intent

Context

Clarify

Fulfill

Generate

UserInput --> Intent

Intent --> Context

Context --> Fulfill

Context --> Clarify

Clarify --> Generate

Fulfill --> Generate
```

---

## Responsibilities

- Route requests
- Use context
- Request clarification
- Handle follow-up questions
- Recover from errors

---

# 11. Clarification Strategy

The system requests additional information when needed.

---

## Missing Performer Example

```text
User:
Show assignments
```

Assistant:

```text
Please specify a performer name.
```

---

## Missing Costume Example

```text
User:
Show alterations
```

Assistant:

```text
Please specify a costume name.
```

---

## Clarification Workflow

```mermaid
flowchart LR

Input

MissingInfo

AskQuestion

UserReply

Continue

Input --> MissingInfo

MissingInfo --> AskQuestion

AskQuestion --> UserReply

UserReply --> Continue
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

DialogueManager --> AssignmentModule
DialogueManager --> InventoryModule
DialogueManager --> ContinuityModule
DialogueManager --> ConflictModule
DialogueManager --> AlterationModule
```

---

# 13. Database Architecture

SQLite acts as the centralized storage system.

```mermaid
flowchart LR

Performers

Costumes

Scenes

Assignments

Alterations

SQLite

Performers --> SQLite

Costumes --> SQLite

Scenes --> SQLite

Assignments --> SQLite

Alterations --> SQLite
```

---

# 14. Entity Relationship Diagram

```mermaid
erDiagram

PERFORMERS ||--o{ ASSIGNMENTS : receives

COSTUMES ||--o{ ASSIGNMENTS : assigned

SCENES ||--o{ ASSIGNMENTS : contains

COSTUMES ||--o{ ALTERATIONS : modified

PERFORMERS {

int performer_id
string performer_name
string role_name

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

# 15. Retrieval Architecture

Database retrieval occurs after successful intent detection.

```mermaid
flowchart LR

Intent

SQLGenerator

Database

Results

Response

Intent --> SQLGenerator

SQLGenerator --> Database

Database --> Results

Results --> Response
```

---

# 16. Response Generation Design

The assistant generates structured responses.

---

## Success Response

```text
✅ Assignment retrieved successfully.
```

---

## Clarification Response

```text
⚠ Please specify a performer name.
```

---

## Failure Response

```text
❌ Performer not found.
```

---

## Response Workflow

```mermaid
flowchart TD

Results

Success

Warning

Failure

FinalResponse

Results --> Success
Results --> Warning
Results --> Failure

Success --> FinalResponse
Warning --> FinalResponse
Failure --> FinalResponse
```

---

# 17. Multi-Page User Interface Design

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

Analytics

Home --> Chat

Home --> Assignments
Home --> Inventory
Home --> Continuity
Home --> Conflicts
Home --> Alterations
Home --> Analytics
```

---

# 18. Analytics Architecture

Plotly dashboards visualize operational information.

```mermaid
flowchart LR

SQLite

Pandas

Plotly

Dashboard

SQLite --> Pandas

Pandas --> Plotly

Plotly --> Dashboard
```

---

## Dashboard Features

- Inventory Status Distribution
- Assignment Statistics
- Alteration Trends
- Costume Category Analysis
- Performer Workload Distribution

---

# 19. State Management Design

Conversation state is managed using Streamlit Session State.

```mermaid
stateDiagram-v2

[*] --> SessionStart

SessionStart --> UserMessage

UserMessage --> MemoryUpdate

MemoryUpdate --> AssistantResponse

AssistantResponse --> UserMessage

AssistantResponse --> SessionEnd
```

---

# 20. Deployment Architecture

```mermaid
flowchart LR

Browser

Streamlit

Python

SQLite

Plotly

Browser --> Streamlit

Streamlit --> Python

Python --> SQLite

Python --> Plotly
```

---

# 21. Security Considerations

The system incorporates:

- Parameterized SQL queries
- Local database storage
- Externalized API credentials (`GEMINI_API_KEY` stored in `.env` / environment variables / Streamlit secrets and excluded from Git via `.gitignore`)
- Gemini API key sent via the `x-goog-api-key` header (not URL query parameters) with a bounded timeout and graceful offline fallback
- Input validation
- Controlled session memory
- Exception handling

---

# 22. Future Architecture Enhancements

Future improvements include:

```mermaid
mindmap
  root((Future Enhancements))
    NLP Models
      spaCy
      Transformers
    Voice Interface
    Image Recognition
      DeepFashion2
      Fashionpedia
    Cloud Deployment
    Authentication
    PostgreSQL
```

---

# 23. Architecture Validation

| Requirement | Supported |
|-------------|-----------|
| Intent Recognition | ✅ |
| Entity Extraction | ✅ |
| Context Memory | ✅ |
| Clarification Questions | ✅ |
| Multi-turn Conversation | ✅ |
| Database Retrieval | ✅ |
| Dashboard Analytics | ✅ |
| Error Recovery | ✅ |

---

# 24. Conclusion

The proposed architecture transforms the Theatre Costume and Wardrobe Continuity Assistant from a traditional database application into a Conversational AI system. The design integrates intent recognition, entity extraction, context memory, dialogue management, retrieval mechanisms, and response generation to provide a natural language interface for theatre wardrobe operations. The architecture fully supports the conversational requirements identified in D1 and serves as the foundation for implementation in D3.