PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS continuity_reviews;
DROP TABLE IF EXISTS inventory_log;
DROP TABLE IF EXISTS alterations;
DROP TABLE IF EXISTS assignments;
DROP TABLE IF EXISTS scenes;
DROP TABLE IF EXISTS performers;
DROP TABLE IF EXISTS roles;
DROP TABLE IF EXISTS costumes;
DROP TABLE IF EXISTS productions;

CREATE TABLE productions (
    production_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL UNIQUE,
    season TEXT,
    director TEXT,
    status TEXT NOT NULL DEFAULT 'Active'
        CHECK (status IN ('Planned', 'Active', 'Completed', 'Archived')),
    start_date TEXT,
    end_date TEXT
);

CREATE TABLE roles (
    role_id INTEGER PRIMARY KEY,
    production_id INTEGER NOT NULL,
    role_name TEXT NOT NULL,
    role_type TEXT NOT NULL DEFAULT 'Principal'
        CHECK (role_type IN ('Principal', 'Supporting', 'Ensemble')),
    description TEXT,
    FOREIGN KEY (production_id) REFERENCES productions(production_id) ON DELETE CASCADE,
    UNIQUE (production_id, role_name)
);

CREATE TABLE performers (
    performer_id INTEGER PRIMARY KEY,
    performer_name TEXT NOT NULL,
    role_id INTEGER,
    role_name TEXT NOT NULL,
    size TEXT CHECK (size IN ('XS', 'S', 'M', 'L', 'XL', 'XXL')),
    experience_level TEXT NOT NULL DEFAULT 'Intermediate'
        CHECK (experience_level IN ('Beginner', 'Intermediate', 'Advanced')),
    contact_email TEXT UNIQUE,
    availability_status TEXT NOT NULL DEFAULT 'Available'
        CHECK (availability_status IN ('Available', 'Unavailable', 'On Leave')),
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE SET NULL
);

CREATE TABLE costumes (
    costume_id INTEGER PRIMARY KEY,
    asset_tag TEXT NOT NULL UNIQUE,
    costume_name TEXT NOT NULL,
    category TEXT NOT NULL,
    size TEXT CHECK (size IN ('XS', 'S', 'M', 'L', 'XL', 'XXL')),
    color TEXT,
    condition_grade TEXT NOT NULL DEFAULT 'Good'
        CHECK (condition_grade IN ('New', 'Good', 'Fair', 'Damaged')),
    status TEXT NOT NULL DEFAULT 'Available'
        CHECK (status IN ('Available', 'In Use', 'Missing', 'Repair', 'Retired')),
    storage_location TEXT NOT NULL,
    estimated_value REAL NOT NULL DEFAULT 0 CHECK (estimated_value >= 0)
);

CREATE TABLE scenes (
    scene_id INTEGER PRIMARY KEY,
    production_id INTEGER NOT NULL,
    act_number INTEGER NOT NULL CHECK (act_number >= 1),
    scene_order INTEGER NOT NULL CHECK (scene_order >= 1),
    scene_name TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0),
    quick_change_required TEXT NOT NULL DEFAULT 'No'
        CHECK (quick_change_required IN ('Yes', 'No')),
    FOREIGN KEY (production_id) REFERENCES productions(production_id) ON DELETE CASCADE,
    UNIQUE (production_id, scene_order),
    UNIQUE (production_id, scene_name)
);

CREATE TABLE assignments (
    assignment_id INTEGER PRIMARY KEY,
    performer_id INTEGER NOT NULL,
    costume_id INTEGER NOT NULL,
    scene_id INTEGER NOT NULL,
    role_id INTEGER,
    assignment_status TEXT NOT NULL DEFAULT 'Assigned'
        CHECK (assignment_status IN ('Assigned', 'Fitted', 'Cancelled')),
    assignment_date TEXT NOT NULL,
    notes TEXT,
    FOREIGN KEY (performer_id) REFERENCES performers(performer_id) ON DELETE CASCADE,
    FOREIGN KEY (costume_id) REFERENCES costumes(costume_id) ON DELETE CASCADE,
    FOREIGN KEY (scene_id) REFERENCES scenes(scene_id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE SET NULL,
    UNIQUE (performer_id, costume_id, scene_id)
);

CREATE TABLE alterations (
    alteration_id INTEGER PRIMARY KEY,
    costume_id INTEGER NOT NULL,
    performer_id INTEGER,
    alteration_date TEXT NOT NULL,
    tailor_name TEXT NOT NULL,
    alteration_type TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Completed'
        CHECK (status IN ('Requested', 'In Progress', 'Completed')),
    cost REAL NOT NULL DEFAULT 0 CHECK (cost >= 0),
    remarks TEXT,
    FOREIGN KEY (costume_id) REFERENCES costumes(costume_id) ON DELETE CASCADE,
    FOREIGN KEY (performer_id) REFERENCES performers(performer_id) ON DELETE SET NULL
);

CREATE TABLE inventory_log (
    log_id INTEGER PRIMARY KEY,
    costume_id INTEGER NOT NULL,
    action_type TEXT NOT NULL
        CHECK (action_type IN ('Check-Out', 'Check-In', 'Repair Sent', 'Repair Completed', 'Marked Missing', 'Found', 'Audit')),
    previous_status TEXT,
    new_status TEXT,
    action_date TEXT NOT NULL,
    performed_by TEXT NOT NULL,
    notes TEXT,
    FOREIGN KEY (costume_id) REFERENCES costumes(costume_id) ON DELETE CASCADE
);

CREATE TABLE continuity_reviews (
    review_id INTEGER PRIMARY KEY,
    performer_id INTEGER NOT NULL,
    scene_id INTEGER NOT NULL,
    expected_costume_id INTEGER,
    review_status TEXT NOT NULL DEFAULT 'Pending'
        CHECK (review_status IN ('Pending', 'Verified', 'Flagged')),
    reviewed_by TEXT,
    review_date TEXT,
    notes TEXT,
    FOREIGN KEY (performer_id) REFERENCES performers(performer_id) ON DELETE CASCADE,
    FOREIGN KEY (scene_id) REFERENCES scenes(scene_id) ON DELETE CASCADE,
    FOREIGN KEY (expected_costume_id) REFERENCES costumes(costume_id) ON DELETE SET NULL,
    UNIQUE (performer_id, scene_id)
);

CREATE INDEX idx_performers_name ON performers(performer_name COLLATE NOCASE);
CREATE INDEX idx_performers_role_id ON performers(role_id);
CREATE INDEX idx_costumes_name ON costumes(costume_name COLLATE NOCASE);
CREATE INDEX idx_costumes_status ON costumes(status);
CREATE INDEX idx_scenes_production_order ON scenes(production_id, scene_order);
CREATE INDEX idx_assignments_performer ON assignments(performer_id);
CREATE INDEX idx_assignments_costume_scene ON assignments(costume_id, scene_id);
CREATE INDEX idx_alterations_costume ON alterations(costume_id);
CREATE INDEX idx_alterations_performer ON alterations(performer_id);
CREATE INDEX idx_inventory_log_costume ON inventory_log(costume_id);
CREATE INDEX idx_continuity_reviews_performer ON continuity_reviews(performer_id);
