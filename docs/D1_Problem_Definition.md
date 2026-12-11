# D1 – Problem Definition and Use Cases

# Theatre Costume and Wardrobe Continuity Assistant

---

# 1. Introduction

Theatre productions involve extensive coordination between performers, costume designers, wardrobe managers, costume assistants, and stage managers. During rehearsals and live performances, costume-related mistakes such as missing garments, continuity inconsistencies, incorrect assignments, and untracked alterations can negatively affect production quality.

Managing these operations manually using spreadsheets, notebooks, and messaging applications becomes increasingly difficult as the number of performers, costumes, and scenes grows.

To address these challenges, this project proposes a Conversational AI-based Theatre Costume and Wardrobe Continuity Assistant capable of answering wardrobe-related questions, maintaining conversational context, tracking costume inventory, verifying continuity, and assisting production teams through natural language interaction.

---

# 2. Problem Statement

The wardrobe department of a theatre production must continuously manage:

- Performer costume assignments
- Costume inventory
- Scene-by-scene continuity
- Costume alterations
- Missing costumes
- Performance readiness
- Cast and role directories

Traditional management approaches generally require users to manually search through spreadsheets and production records. These methods introduce several issues:

### Assignment Errors
Costumes may be assigned incorrectly to performers.

### Continuity Issues
Costumes may unintentionally change between scenes.

### Inventory Problems
Missing or damaged costumes may only be discovered shortly before performances.

### Communication Delays
Wardrobe staff must frequently answer repetitive information requests.

### Lack of Context Awareness
Traditional systems cannot understand natural language queries or remember previous conversation context.

The proposed solution aims to provide an intelligent conversational interface that simplifies wardrobe management through natural language interaction.

---

# 3. Project Goal

The primary goal of the project is to design and implement a Conversational AI system that assists theatre production teams by answering costume-related questions and maintaining wardrobe information through a centralized database.

The assistant should understand user requests, retrieve relevant information, maintain conversation context, and provide meaningful responses.

---

# 4. Project Objectives

## Primary Objectives

### O1 – Conversational Interaction
Enable users to interact with the system using natural language.

Example:
```text
Show Emma Johnson's costumes
```

### O2 – Intent Recognition
Automatically identify user intent. Supported intents include:
- Assignment Lookup
- Inventory Monitoring
- Continuity Verification
- Conflict Detection
- Alteration Tracking
- Performer Listing

### O3 – Context Retention
Support multi-turn conversations.

Example:
```text
User:
Show Emma Johnson assignments

Assistant:
Royal Velvet Gown

User:
Is it available?

Assistant:
Royal Velvet Gown is Available
```

### O4 – Clarification Handling
Request missing information when necessary.

Example:
```text
User:
Show costume details

Assistant:
Please specify a performer or costume name.
```

### O5 – Graceful Error Recovery
Respond appropriately when requests cannot be completed.

Example:
```text
User:
Show assignments for Actor999

Assistant:
No performer found with that name.
```

---

# 5. Target Users

| User | Responsibilities |
|--------|------------------|
| Costume Designer | Designs costumes and reviews modifications |
| Wardrobe Manager | Assigns costumes and monitors availability |
| Costume Assistant | Records repairs and alterations |
| Stage Manager | Verifies scene readiness |
| Production Manager | Reviews overall costume operations |
| Theatre Students | Uses the system for educational productions |

---

# 6. Scope of the Project

## In Scope

### Conversational Features
- Natural language interaction
- Intent detection
- Context tracking
- Clarification generation

### Wardrobe Management
- Costume assignments
- Inventory status
- Continuity verification
- Conflict detection
- Alteration history
- Performer directory

### Analytics
- Inventory statistics
- Assignment statistics
- Dashboard visualizations

---

## Out of Scope

The following features are not included:
- Costume manufacturing
- Voice recognition
- RFID tracking
- Ticket booking
- Lighting control
- Sound system integration
- Financial accounting

---

# 7. System Overview

The proposed system combines:

```text
Conversational AI
+
Wardrobe Database
+
Analytics Dashboard
```

to create an intelligent theatre wardrobe assistant.

The assistant can answer questions such as:

```text
Show Emma Johnson assignments

Show missing costumes

Check continuity for Queen Eleanor

Show alterations for Royal Velvet Gown

Is it available?

Show all performers
```

---

## 7.1 Actors and Use Case Diagram

```mermaid
flowchart LR
    CD(["Costume Designer"])
    WM(["Wardrobe Manager"])
    SM(["Stage Manager"])
    CA(["Costume Assistant"])
    subgraph System["Wardrobe Assistant"]
        UC1["Look up assignments"]
        UC2["Check inventory status"]
        UC3["Verify continuity"]
        UC4["Detect conflicts"]
        UC5["Review alterations"]
        UC6["List performers"]
        UC7["Ask follow-up question"]
        UC8["View analytics dashboard"]
    end
    CD --> UC1
    CD --> UC3
    WM --> UC2
    WM --> UC4
    WM --> UC8
    SM --> UC3
    SM --> UC6
    CA --> UC5
    CA --> UC2
    UC1 -.->|extends| UC7
    UC2 -.->|extends| UC7
```

## 7.2 Typical Conversational Exchange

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

# 8. Expected Benefits

| Benefit | Description |
|----------|-------------|
| Reduced Human Error | Automated validation reduces mistakes |
| Faster Information Retrieval | Users ask questions instead of searching spreadsheets |
| Improved Communication | Centralized costume information |
| Better Continuity Management | Automatic continuity checking |
| Enhanced Readiness | Early identification of wardrobe issues |
| Educational Value | Demonstrates Conversational AI concepts |

---

# 9. Functional Requirements

## FR1
The system shall accept natural language input.

## FR2
The system shall identify user intent.

## FR3
The system shall extract performer names from conversations.

## FR4
The system shall extract costume names from conversations.

## FR5
The system shall maintain conversation context.

## FR6
The system shall retrieve performer assignments.

## FR7
The system shall display inventory information.

## FR8
The system shall verify continuity information.

## FR9
The system shall retrieve alteration records.

## FR10
The system shall detect assignment conflicts.

## FR11
The system shall ask clarification questions for incomplete queries.

## FR12
The system shall provide error recovery responses.

## FR13
The system shall display analytics dashboards.

## FR14
The system shall store wardrobe information in a database.

## FR15
The system shall list all performers and their assigned roles.

---

# 10. Non-Functional Requirements

| Requirement | Description |
|------------|-------------|
| Performance | Response generation < 5 seconds |
| Reliability | No unexpected application crashes |
| Usability | Simple conversational interface |
| Maintainability | Modular architecture |
| Scalability | Support larger datasets in future |
| Availability | Operates locally without internet |

---

# 11. Conversational Use Cases

## UC1 – Assignment Retrieval
**Input:** `Show assignments for Emma Johnson`
**System Response:** Assignments list.

## UC2 – Inventory Check
**Input:** `Show missing costumes`
**System Response:** Missing Costumes list.

## UC3 – Continuity Verification
**Input:** `Check continuity for Emma Johnson`
**System Response:** Scene-by-scene continuity list.

## UC4 – Multi-Turn Context
**Input:** `Is it available?` (after assignment query)
**System Response:** Clarification if multiple costumes, or status if one.

## UC5 – Ambiguous Query Recovery
**Input:** `Show costume information`
**System Response:** Asks for performer or costume name.

## UC6 – Alteration Retrieval
**Input:** `Show alterations for Royal Velvet Gown`
**System Response:** Alteration history details.

## UC7 – Conflict Detection
**Input:** `Check costume conflicts`
**System Response:** Conflict report.

## UC8 – Performer Listing
**Input:** `Who are the performers?` or `Show all cast`
**System Response:** 
```text
🎭 Performers in the Production

• Amelia Martin as General Marcus
• Benjamin Thomas as Messenger
• Charlotte Anderson as Village Elder
• David Miller as King Richard
...
```

---

# 12. Success Metrics

| Metric | Target |
|---------|----------|
| Intent Recognition Accuracy | ≥ 90% |
| Assignment Retrieval Accuracy | ≥ 95% |
| Inventory Accuracy | ≥ 95% |
| Multi-turn Context Success | ≥ 90% |
| Query Response Time | < 5 seconds |
| System Availability | ≥ 99% |

---

# 13. Risks and Challenges

| Risk | Impact |
|--------|---------|
| Ambiguous user queries | Incorrect intent detection |
| Missing data | Incomplete responses |
| Context misinterpretation | Conversation errors |
| Large datasets | Performance reduction |

---

# 14. Expected Deliverables

The completed project will include:
- Conversational AI Assistant
- Streamlit Web Application
- SQLite Database
- Analytics Dashboard
- Automated Test Suite
- Documentation (D1–D5)
- Demonstration Scenarios

---

# 15. Conclusion

The Theatre Costume and Wardrobe Continuity Assistant aims to improve wardrobe operations through the use of Conversational AI. By combining natural language interaction, dialogue management, context retention, database retrieval, and analytics, the system enables theatre production teams to quickly access costume information, identify issues, and maintain performance readiness. The project serves as a practical implementation of Conversational AI concepts while addressing a real-world theatre management challenge.