# D4 – Testing and Limitations

# Theatre Costume and Wardrobe Continuity Assistant

---

# 1. Introduction

This document presents the testing strategy, test execution results, conversational evaluation, identified limitations, and future enhancements for the Theatre Costume and Wardrobe Continuity Assistant.

Testing focuses not only on data retrieval accuracy but also on conversational behavior, context retention, clarification handling, and dialogue quality.

---

# 2. Testing Objectives

| Objective | Description |
|------------|-------------|
| Intent Recognition | Verify correct intent classification |
| Entity Extraction | Verify performer and costume identification |
| Context Retention | Verify multi-turn memory |
| Retrieval Accuracy | Verify database query results |
| Conversational Quality | Verify response usefulness |
| System Reliability | Verify stability and error handling |

---

# 3. Unit Testing

Unit testing was implemented using Pytest.

## Executed Command
```bash
.venv\Scripts\python.exe -m pytest --junitxml=junit.xml --durations=10
```

## Result (final run, 10 Dec 2026)
```text
113 tests
113 passed, 0 failed, 0 errors in 81.84s
Python 3.14.6, pytest 9.2.0, offline (no Gemini key)
```

Raw output: [reports/pytest_report.txt](../reports/pytest_report.txt); per-test table: [reports/pytest_report.html](../reports/pytest_report.html).

## Run History

| Run | State of the code | Result |
|---|---|---|
| 1 | Original `tests/conftest.py` | 63 passed, 2 failed, 48 errors |
| 2 | `conftest.py` aligned with `schema.sql` | 87 passed, 26 failed, 0 errors |
| 3 | Alteration module restored, foreign keys enabled, tests updated | **113 passed** |

Run 2 failures by area:

```mermaid
pie showData title Run 2 failures by area (26 of 113 tests)
    "Alteration" : 23
    "Analytics" : 2
    "Database model" : 1

```

## Root Causes and Fixes

```mermaid
flowchart LR
    subgraph A["48 fixture errors (run 1)"]
        direction LR
        A1["conftest inserted rows without<br/>asset_tag, production_id, ..."] --> A2["NOT NULL constraint failed"] --> A3["Fix: fixture matches schema.sql"]
    end
    subgraph B["23 alteration failures (run 2)"]
        direction LR
        B1["Merge resolutions dropped the<br/>validated, name-based API"] --> B2["Page form and tests<br/>call a signature that no longer exists"] --> B3["Fix: validated API restored<br/>in modules/alteration.py"]
    end
    subgraph C["3 other failures (run 2)"]
        direction LR
        C1["Stale analytics tests (2);<br/>foreign keys never enabled (1)"] --> C2["NULL status vs NOT NULL; 2 new KPI keys;<br/>no PRAGMA foreign_keys"] --> C3["Fix: tests updated;<br/>PRAGMA foreign_keys = ON"]
    end
    subgraph D["1 timeout (run 3)"]
        direction LR
        D1["Cold Streamlit start<br/>took 37 s"] --> D2["10 s AppTest limit exceeded"] --> D3["Fix: timeout raised to 120 s"]
    end

```

| Area | Finding | Fix |
|---|---|---|
| Test fixture (48 errors) | `tests/conftest.py` predated `schema.sql`: `costumes.asset_tag`, and `scenes.production_id`, `scene_order`, `duration_minutes` are NOT NULL, and scenes need a parent production. | Fixture updated to supply them. |
| Alteration module (23 failures) | Merge-conflict resolutions (`57a58da`, `1e1613e`) replaced the validated, name-based `add_alteration`, the per-costume `get_alteration_summary`, the `date/tailor/type/remarks` history keys and the log calls with an id-based version without validation. `pages/5_Alterations.py` still called the old signature, so its **Record a new alteration form would have failed** and its history table would have shown wrong columns. This was an application defect, not only a test problem. | `modules/alteration.py` restored: input validation (`AlterationError` for blank fields, bad or future dates, over-long text, unknown costume, bad status or cost), per-costume summary, history keys, logging. `add_alteration` accepts the page's positional call and also the `costume_id=` / `tailor_name=` keywords used by `test_database_model.py`. Also supports optional `performer_id`, `status`, `cost`. `db_connection()` context manager added to `modules/database.py`. |
| Logging assertions (4 tests) | The alteration module had no log calls, so `caplog` had nothing to capture. (An earlier version of this report blamed `propagate = False`; that was wrong, since `caplog` works for the analytics tests.) | Covered by the restored module. |
| Foreign keys (1 failure) | `get_connection()` never ran `PRAGMA foreign_keys = ON`, so the schema's foreign keys and `ON DELETE CASCADE` rules were not enforced at runtime. | Enabled in `modules/database.get_connection()`. |
| Analytics (2 failures) | One test set `status = NULL`, which the schema now forbids; the KPI test did not expect the new `active_conflicts` and `attention_costumes` keys. | Null-status test now uses a legacy table without the constraint; KPI expectations updated. |
| Streamlit page test (1 timeout in run 3) | A cold Streamlit start took 37 s on this machine (1.5 s warm), above the 10 s `AppTest` limit. | Timeout raised to 120 s in `tests/test_streamlit_pages.py`. |

**Caveat.** Enabling foreign keys changes runtime behaviour for every connection. All 113 tests pass with it on, but the Streamlit pages were only exercised by the page-render tests and a manual look at the Alterations page, so write paths that previously relied on unenforced constraints should be re-checked.

*Earlier documentation claimed "30 passed"; that figure did not match any recorded run and is superseded by the numbers above.*

## Tested Modules

| Module | Status |
|-----------|---------|
| Intent Detection | ✅ Pass (17/17) |
| Assignment Retrieval | ✅ Pass (2/2) |
| Inventory Module | ✅ Pass (1/1) |
| Continuity Module | ✅ Pass (7/7) |
| Conflict Module | ✅ Pass (1/1) |
| Alteration Module | ✅ Pass (40/40) |
| Analytics | ✅ Pass (30/30) |
| Database model | ✅ Pass (5/5) |
| Conversation Memory | ✅ Pass (1/1) |
| Logging | ✅ Pass (7/7) |
| Streamlit pages | ✅ Pass (2/2) |

---

# 4. Conversational AI Testing

## CT-01 Context Retention

**User:** `Show assignments for Emma Johnson`
**Assistant:** `Royal Velvet Gown, Queen's Diamond Tiara`
**User:** `Is it available?`
**Assistant:** `Which costume would you like me to check? • Royal Velvet Gown • Queen's Diamond Tiara`

**Status:** ✅ PASS (reproduced live on 10 Dec 2026; response lists both costumes in alphabetical order)

![Live multi-turn chat](../screenshots/chat_conversation.png)

## CT-02 Clarification Handling
**User:** `Show assignments`
**Assistant:** `Please specify a performer name.`
**Status:** ✅ PASS

## CT-03 Performer Directory
**User:** `Who are the performers?`
**Assistant:** Returns a formatted list of names and roles (e.g., Emma Johnson as Queen Eleanor).
**Status:** ✅ PASS

---

# 4.1 Application Screenshots

### Home

![Home](../screenshots/home.png)

### Chat

![Chat](../screenshots/chat_conversation.png)

### Assignments

![Assignments](../screenshots/assignment.png)

### Inventory

![Inventory](../screenshots/inventory.png)

### Continuity

![Continuity](../screenshots/continuity.png)

### Conflicts

![Conflicts](../screenshots/conflicts.png)

### Alterations

![Alterations](../screenshots/alteration.png)

### Analytics

![Analytics](../screenshots/analytics.png)

### Performers

![Performers](../screenshots/performers.png)

### Inventory Log

![Inventory Log](../screenshots/inventory_log.png)

---

# 5. Performance Testing

| Operation | Average Time |
|-------------|-------------|
| Intent Detection | < 0.01 sec |
| Entity Extraction | < 0.05 sec |
| Assignment Retrieval | < 0.10 sec |
| Inventory Lookup | < 0.10 sec |
| Continuity Query | < 0.15 sec |
| Dashboard Loading | < 2.00 sec |

---

# 6. Identified Limitations

## L1 – Rule-Based Intent Recognition
Current intent recognition relies on manually defined keywords plus LLM fallback.

## L2 – Exact Entity Matching
`modules/entity_extractor.py` performs direct matching (case-insensitive substring). Spelling variations may fail (e.g., `Emma Jonson` instead of `Emma Johnson`).

## L3 – Session-Based Memory
Conversation context is maintained only during the current Streamlit session.

## L4 – Local Database
SQLite is suitable for academic projects but not for large multi-user deployments.

## L5 – No Voice Interface
Conversations are text-based only.

## L6 – No Computer Vision
The system cannot identify costumes from images.

## L7 – Test Fixture Drift
The shared fixture in `tests/conftest.py` had drifted from `database/schema.sql` and left 48 tests in error. It was fixed on 10 Dec 2026, which exposed real defects in the alteration module and foreign-key handling that were then fixed (see Section 3).

## L8 – Unmeasured Performance
The timings in Section 5 are not backed by a committed benchmark script or log.

---

# 7. Overall Evaluation

| Category | Result |
|-----------|---------|
| Functional Testing | ✅ Pass |
| Conversational Testing | ✅ Pass |
| Integration Testing | ✅ Pass |
| Dashboard Testing | ✅ Pass |
| Error Handling | ✅ Pass |
| Automated Testing | ✅ 113 passed |

---

# 8. Conclusion

Testing demonstrates that the Theatre Costume and Wardrobe Continuity Assistant successfully fulfills the objectives established in D1 and implemented in D3. The system supports intent recognition, entity extraction, conversational context management, retrieval-based responses, continuity verification, conflict detection, inventory tracking, alteration management, performer directory listing, and analytics visualization.