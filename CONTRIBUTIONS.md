# Contributions

**Group 65** — Theatre Costume and Wardrobe Continuity Assistant  
**Video Demo Link:** https://1drv.ms/v/c/02b1b7de316acdc3/IQDASisXJyoOSZcLRTMJhRseAe4VAM1nv4nl2Zv8sUldjRs

| Member | Registration No. | Technical Contribution | Video Timestamp | Demonstrated Component | Repository Evidence (Files & Commits) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **R N Sarma Bollapinni** | 2025aa05294 | Architecture, Streamlit, Schema, Datasets, Database seeding, Intent, Inventory, Performer modules | 00:00–09:00 | System architecture, Home dashboard, DB seeding, Intent engine, Inventory & Performers pages | `app.py`, `database/schema.sql`, `database/seed_generator.py`, `database/init_db.py`, `modules/intent.py`, `modules/inventory.py`, `pages/2_Inventory.py`, `pages/7_Performers.py`, `pages/8_Inventory_Log.py` <br>Commits (`brnsarma`): `d5deb80`, `31eb072` |
| **Fouzan Ashraf** | 2025ab05236 | Continuity implementation, Dialogue manager, Dialogue retrieval, Memory, Entity resolution | 09:00–14:38 | Multi-turn chat memory, entity resolution, clarification handling, and Continuity Checker page | `modules/continuity.py`, `modules/dialogue_manager.py`, `modules/memory.py`, `modules/entity_extractor.py`, `pages/3_Continuity.py` <br>Commits (`fouzan-ashraf`): `6650edb`, `3860b29` |
| **Madhu Mathi B** | 2024ad05229 | Assignments, Conflicts, Testing, Documentation, Conversational Assistant | 14:38–20:30 | Costume Assignments, Conflict & Fit Detector, Chat UI edge cases, and documentation | `modules/assignment.py`, `modules/conflict.py`, `pages/0_Wardrobe_Assistant_Chat.py`, `pages/1_Assignments.py`, `pages/4_Conflicts.py`, `docs/D1_Problem_Definition.md`, `docs/User_Manual.md` <br>Commits (`madhubits07`): `bd27070`, `5465d5e` |
| **Ganesh Kumar P** | 2025aa05244 | Alterations, Analytics, Unit testing, Documentation, Test reports and limitations analysis | 20:30–26:51 | Alteration History, Theatre Analytics Dashboard, Pytest suite, and limitations | `modules/alteration.py`, `modules/analytics.py`, `pages/5_Alterations.py`, `pages/6_Analytics.py`, `tests/`, `reports/pytest_report.txt`, `docs/D4_Testing_And_Limitations.md` <br>Commits (`2025aa05244-web`): `23b3334`, `3ab18a5` |

## Repository Workflows

- Feature work uses topic branches created from `fouzan-continuity` / `main`.
- Pull requests are opened for substantive code changes.
- Tests must pass (`python -m pytest` — 113 passed) before merging.
- Documentation changes reference the implementation commit or branch used for validation.

## Shared Deliverables

Architecture and design documents, testing evidence, transcript evidence, the technical report (`Group_65_A1_PhaseI_Report.pdf`), and the team presentation are shared deliverables. Individual GitHub commit histories and branch ownership demonstrate personal contributions.
