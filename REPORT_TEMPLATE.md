# Technical Report

## Project

Theatre Costume and Wardrobe Continuity Assistant

## Team

| Name | Student ID |
|---|---|
| Fouzan Ashraf | 2025ab05236 |
| R N Sarma Bollapinni | 2025aa05294 |
| Madhu Mathi B | 2024ad05229 |
| Ganesh Kumar P | 2025aa05244 |

## 1. Problem and scope

The application helps theatre teams manage performer assignments, costume inventory, continuity, alterations and costume conflicts through a conversational interface backed by SQLite.

## 2. Architecture

The system is organized as Streamlit presentation pages, Python intent/entity/dialogue modules, SQLite data access modules and Pandas/Plotly analytics components.

See:

- `D1_Problem_Definition.md`
- `D2_Architecture_And_Design.md`
- `D3_Working_Implementation.md`
- `D4_Testing_And_Limitations.md`

## 3. Implementation

The application provides:

- Five specialty pages in addition to the conversational chat page
- Rule-based intent detection
- Entity lookup against SQLite
- Session-based conversation memory
- Assignment, inventory, continuity, conflict and alteration retrieval
- Plotly analytics and unit tests

## 4. Setup and reproducibility

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python database/seed_generator.py
python database/create_database.py
python database/init_db.py
streamlit run app.py
```

## 5. Testing

Run:

```bash
python -m pytest
```

Test modules cover intent recognition, assignments, inventory, continuity, conflicts, alterations and memory behavior. Full test evidence should be pasted into `reports/pytest_report.txt` after the final run.

## 6. Limitations

The existing implementation is rule-based rather than a learned NLP model. Conversation memory is session-only, entities require database-name matching or role matching, and SQLite is suitable for local or demonstration use rather than concurrent cloud production. The system is text-only and does not recognize costume images or voice.

## 7. AI assistance disclosure

AI tools may be used to draft documentation and suggest code improvements. The team is responsible for reviewing, testing and validating all submitted work.

## 8. Sources

- Python: https://docs.python.org/
- Streamlit: https://docs.streamlit.io/
- SQLite: https://www.sqlite.org/docs.html
- Pandas: https://pandas.pydata.org/docs/
- Plotly: https://plotly.com/python/
- Pytest: https://docs.pytest.org/
