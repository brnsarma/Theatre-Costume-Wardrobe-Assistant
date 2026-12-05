# D3 – Working Implementation

# Theatre Costume and Wardrobe Continuity Assistant

---

# 1. Introduction

This document describes the implementation of the Theatre Costume and Wardrobe Continuity Assistant. The project has been implemented as a Conversational AI application capable of understanding wardrobe-related queries, maintaining dialogue context, retrieving information from a structured database, and presenting results through both conversational responses and analytical dashboards.

The implementation combines:

- Conversational AI
- Dialogue Management
- Context Memory
- Database Retrieval
- Streamlit User Interface
- Plotly Analytics
- Automated Testing

The completed system demonstrates the complete conversational pipeline from user request to response generation.

---

# 2. Implementation Objectives

The implementation addresses the following goals:

1. Support natural language interaction.
2. Identify user intent.
3. Extract entities from user queries.
4. Maintain conversation context.
5. Retrieve information from SQLite.
6. Generate human-readable responses.
7. Visualize operational analytics.
8. Provide multi-turn conversational interaction.
9. Support automated testing.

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

├── database/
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

# 6. Database Implementation

SQLite is used as the primary storage mechanism.

---

## Database Tables

### Performers

Stores actor information.

| Field |
|---------|
| performer_id |
| performer_name |
| role_name |
| experience_level |
| contact_email |
| availability_status |

---

### Costumes

Stores wardrobe inventory.

| Field |
|---------|
| costume_id |
| costume_name |
| category |
| size |
| color |
| status |
| storage_location |

---

### Scenes

Stores theatrical scene information.

| Field |
|---------|
| scene_id |
| act_number |
| scene_name |
| duration_minutes |
| quick_change_required |

---

### Assignments

Maps performers to costumes and scenes.

---

### Alterations

Maintains costume modification history.

---

# 7. Database Creation Process

The application builds the database using generated datasets.

```mermaid
flowchart LR

Generator[seed_generator.py]

CSV[CSV Datasets]

CreateDB[create_database.py]

InitDB[init_db.py]

SQLite[(wardrobe.db)]

Generator --> CSV

CSV --> InitDB

CreateDB --> SQLite

InitDB --> SQLite
```

---

## Execution Sequence

### Step 1

Generate datasets

```bash
python database/seed_generator.py
```

### Step 2

Create schema

```bash
python database/create_database.py
```

### Step 3

Load records

```bash
python database/init_db.py
```

---

# 8. Dataset Generation

The project uses realistic synthetic theatre data.

---

## Cast Examples

| Performer | Role |
|------------|------|
| Emma Johnson | Queen Eleanor |
| David Miller | King Richard |
| Sophia Wilson | Princess Isabella |
| Michael Brown | Knight Commander |

---

## Costume Examples

| Costume |
|----------|
| Royal Velvet Gown |
| Queen's Diamond Tiara |
| King's Ceremonial Robe |
| Black Battle Armor |
| Royal Court Cape |

---

## Scene Examples

| Scene |
|--------|
| Act I – Royal Court |
| Act II – Secret Council |
| Act III – Battlefield |
| Finale – Coronation Ceremony |

---

# 9. Intent Recognition Module

File:

```text
modules/intent.py
```

The intent engine classifies user requests.

---

## Supported Intents

| Intent | Example |
|----------|----------|
| Assignment | Show assignments for Emma Johnson |
| Inventory | Show missing costumes |
| Continuity | Check continuity |
| Conflict | Check costume conflicts |
| Alteration | Show alterations |

---

## Implementation Flow

```mermaid
flowchart LR

Query

Normalize

CheckKeywords

Intent

Query --> Normalize

Normalize --> CheckKeywords

CheckKeywords --> Intent
```

---

# 10. Entity Extraction Module

File:

```text
modules/entity_extractor.py
```

The entity extraction engine identifies:

- Performers
- Costumes
- Scene references

---

## Example

Input:

```text
Show assignments for Emma Johnson
```

Output:

```text
Actor:
Emma Johnson
```

---

## Entity Retrieval Flow

```mermaid
flowchart LR

Query

KnownEntities

Matching

ExtractedEntity

Query --> Matching

KnownEntities --> Matching

Matching --> ExtractedEntity
```

---

# 11. Conversation Memory

File:

```text
modules/memory.py
```

The memory system supports multi-turn interactions.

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

## Memory Workflow

```mermaid
stateDiagram-v2

[*] --> Empty

Empty --> ActorS*ored

ActorStored --> AssignmentSt*red

AssignmentStored --> FollowUp*uestion

FollowUpQuestion --> Resp*nse

Response --> ActorStored
```
*---

## Example

```text
User:
Sho* Emma Johnson assignments
```

Sto*es:

```python
last_actor = "Emma *ohnson"

last_assignments = [...]
*``

Then:

```text
User:
Is it ava*lable?
```

The system uses previo*s context.

---

# 12. Dialogue Ma*ager

File:

```text
modules/dialo*ue_manager.py
```

This module ser*es as the central conversation con*roller.

---

## Responsibilities
*- Intent routing
- Context retriev*l
- Clarification generation
- Err*r handling
- Database access coord*nation

---

## Workflow

```merma*d
flowchart TD

UserInput

Intent
*Context

Clarify

Fulfill

Generat*Response

UserInput --> Intent

In*ent --> Context

Context --> Clari*y

Context --> Fulfill

Clarify --* GenerateResponse

Fulfill --> Gen*rateResponse
```

---

# 13. Clari*ication Handling

The assistant re*uests additional information whene*er required.

---

## Example 1

U*er:

```text
Show assignments
```
*Assistant:

```text
Please specify*a performer name.
```

---

## Exa*ple 2

User:

```text
Is it availa*le?
```

Assistant:

```text
Which*costume would you like me to check*
```

---

## Clarification Flow

*``mermaid
flowchart LR

Request

M*ssingInformation

ClarificationQue*tion

UserReply

ContinueProcessin*

Request --> MissingInformation

*issingInformation --> Clarificatio*Question

ClarificationQuestion --* UserReply

UserReply --> Continue*rocessing
```

---

# 14. Assignme*t Retrieval Module

File:

```text*modules/assignment.py
```

Respons*bilities:

- Retrieve performer as*ignments
- Query costume assignmen*s
- Generate assignment summaries
*---

# 15. Inventory Module

File:*
```text
modules/inventory.py
```
*Responsibilities:

- Retrieve miss*ng costumes
- Check inventory stat*s
- Monitor availability

---

# 1*. Continuity Module

File:

```tex*
modules/continuity.py
```

Respon*ibilities:

- Compare scene assign*ents
- Validate costume continuity*- Generate continuity reports

---*
## Continuity Logic

```mermaid
f*owchart TD

Assignments

SortScene*

CompareCostumes

CheckChange

Co*tinuity

Assignments --> SortScene*

SortScenes --> CompareCostumes

*ompareCostumes --> CheckChange

Ch*ckChange --> Continuity
```

---

* 17. Conflict Detection Module

Fi*e:

```text
modules/conflict.py
``*

Responsibilities:

- Identify du*licate assignments
- Detect schedu*ing conflicts

---

## Workflow

`*`mermaid
flowchart TD

Assignments*
GroupByScene

CountAssignments

C*eckConflict

ConflictReport

Assig*ments --> GroupByScene

GroupBySce*e --> CountAssignments

CountAssig*ments --> CheckConflict

CheckConf*ict --> ConflictReport
```

---

#*18. Alteration Tracking Module

Fi*e:

```text
modules/alteration.py
*``

Responsibilities:

- Retrieve *lteration history
- Store modifica*ion records
- Generate maintenance*reports

---

# 19. Response Gener*tor

File:

```text
modules/respon*e_generator.py
```

The response g*nerator produces:

### Success Res*onses

```text
✅ Assignment retrie*ed successfully.
```

### Clarific*tion Responses

```text
⚠ Please s*ecify a performer name.
```

### F*ilure Responses

```text
❌ Perform*r not found.
```

---

# 20. Conve*sational UI Implementation

File:
*```text
pages/0_Wardrobe_Assistant*Chat.py
```

Uses:

```python
st.c*at_input()

st.chat_message()

st.*ession_state
```

to provide a con*ersational experience.

---

## Ch*t Workflow

```mermaid
flowchart L*

UserMessage

StoreMessage

Proce*sQuery

GenerateResponse

DisplayResponse

UserMessage --> StoreMessage

StoreMessage --> ProcessQuery

ProcessQuery --> GenerateResponse

GenerateResponse --> DisplayResponse
```

---

# 21. Multi-Page User Interface

The application includes dedicated pages for operational functions.

---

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

---

# 22. Analytics Dashboard

Plotly dashboards provide visual insights.

---

## KPI Metrics

- Total Performers
- Total Costumes
- Missing Costumes
- Assigned Costumes
- Recorded Alterations

---

## Visualizations

### Pie Chart

Costume status distribution.

### Bar Chart

Assignments per scene.

### Line Chart

Alteration trends.

### Treemap

Costume categories.

---

## Dashboard Pipeline

```mermaid
flowchart LR

SQLite

Pandas

Plotly

Streamlit

SQLite --> Pandas

Pandas --> Plotly

Plotly --> Streamlit
```

---

# 23. Error Handling

The implementation includes graceful failure handling.

---

## Performer Not Found

```text
❌ No assignments found for Actor999.
```

---

## Missing Costume Context

```text
⚠ Which costume would you like me to check?
```

---

## Unsupported Input

```text
I didn't understand that request.
```

---

# 24. State Management

Conversation state is stored using:

```python
st.session_state
```

---

## Stored Objects

```python
messages

memory

last_actor

last_costume
```

---

## Lifecycle

```mermaid
stateDiagram-v2

[*] --> NewSession

NewSession --> UserMessage

UserMessage --> MemoryUpdate

MemoryUpdate --> AssistantReply

AssistantReply --> UserMessage

AssistantReply --> SessionEnd
```

---

# 25. Deployment

Installation:

```bash
pip install -r requirements.txt
```

Generate datasets:

```bash
python database/seed_generator.py
```

Initialize database:

```bash
python database/create_database.py

python database/init_db.py
```

Run application:

```bash
streamlit run app.py
```

Run tests:

```bash
pytest tests/
```

---

# 26. Implemented Features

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
| Analytics Dashboard | ✅ |
| Automated Tests | ✅ |

---

# 27. Conclusion

The Theatre Costume and Wardrobe Continuity Assistant has been successfully implemented as a Conversational AI application. The system integrates intent recognition, entity extraction, context memory, dialogue management, database retrieval, analytics dashboards, and automated testing within a modular architecture. The implementation demonstrates how conversational interfaces can improve theatre wardrobe operations by enabling users to access information naturally while maintaining context across interactions.