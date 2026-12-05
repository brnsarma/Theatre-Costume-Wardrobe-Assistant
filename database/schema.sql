DROP TABLE IF EXISTS performers;
DROP TABLE IF EXISTS costumes;
DROP TABLE IF EXISTS scenes;
DROP TABLE IF EXISTS assignments;
DROP TABLE IF EXISTS alterations;
DROP TABLE IF EXISTS inventory_log;

CREATE TABLE performers (
    performer_id INTEGER PRIMARY KEY,
    performer_name TEXT NOT NULL,
    role_name TEXT NOT NULL,
    experience_level TEXT,
    contact_email TEXT,
    availability_status TEXT DEFAULT 'Available'
);

CREATE TABLE costumes (
    costume_id INTEGER PRIMARY KEY,
    costume_name TEXT NOT NULL,
    category TEXT NOT NULL,
    size TEXT,
    color TEXT,
    status TEXT,
    storage_location TEXT,
    estimated_value REAL
);

CREATE TABLE scenes (
    scene_id INTEGER PRIMARY KEY,
    act_number INTEGER,
    scene_name TEXT NOT NULL,
    duration_minutes INTEGER,
    quick_change_required TEXT DEFAULT 'No'
);

CREATE TABLE assignments (
    assignment_id INTEGER PRIMARY KEY,
    performer_id INTEGER,
    costume_id INTEGER,
    scene_id INTEGER,
    assignment_date TEXT,
    FOREIGN KEY (performer_id) REFERENCES performers(performer_id),
    FOREIGN KEY (costume_id) REFERENCES costumes(costume_id),
    FOREIGN KEY (scene_id) REFERENCES scenes(scene_id)
);

CREATE TABLE alterations (
    alteration_id INTEGER PRIMARY KEY,
    costume_id INTEGER,
    alteration_date TEXT,
    tailor_name TEXT,
    alteration_type TEXT,
    remarks TEXT,
    FOREIGN KEY(costume_id)
        REFERENCES costumes(costume_id)
);

CREATE TABLE inventory_log (
    log_id INTEGER PRIMARY KEY,
    costume_id INTEGER,
    action_type TEXT,
    action_date TEXT,
    notes TEXT,
    FOREIGN KEY(costume_id)
        REFERENCES costumes(costume_id)
);