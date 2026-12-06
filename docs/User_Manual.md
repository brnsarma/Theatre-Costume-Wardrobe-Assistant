# User Manual

## Requirements

- Python 3.13 or later
- pip
- SQLite 3

## Installation

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

For Linux/macOS:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Initialize the database

Run from the repository root:

```bash
python database/seed_generator.py
python database/create_database.py
python database/init_db.py
```

`seed_generator.py` creates the synthetic CSV datasets, `create_database.py` creates the schema, and `init_db.py` loads the data into `database/wardrobe.db`.

## Environment setup

No API credentials are required. Copy `.env.example` to `.env` only if you want to document or later extend local configuration:

```bash
cp .env.example .env
```

On Windows Command Prompt:

```bat
copy .env.example .env
```

## Run the application

```bash
streamlit run app.py
```

Open `http://localhost:8501`.

## Run tests

```bash
python -m pytest
```

## Main workflows

### Assignment lookup

Enter a performer name or use the assignments page. Example:

`Show assignments for Emma Johnson`

### Inventory check

Ask:

`Show missing costumes`

### Continuity check

Ask:

`Check continuity for Emma Johnson`

The continuity page also provides inventory status alongside scene assignments.

### Conflict detection

Ask:

`Check costume conflicts`

### Alteration history

Ask:

`Show alterations for Royal Velvet Gown`

## Troubleshooting

- If no records appear, initialize the database again.
- Run commands from the repository root so relative database paths resolve correctly.
- If Streamlit reports a missing module, install `requirements.txt` inside the active virtual environment.
- A performer name such as `Emma` may be ambiguous if more than one performer starts with that name; provide the surname or role.
