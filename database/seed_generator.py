"""Generate normalized synthetic CSV datasets for the wardrobe database."""

from pathlib import Path
import random

import pandas as pd

# =====================================================
# Configuration
# =====================================================

random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
DATASETS_DIR = BASE_DIR / "datasets"
DATASETS_DIR.mkdir(exist_ok=True)

# =====================================================
# PRODUCTIONS
# =====================================================

productions = [
    {
        "production_id": 1,
        "title": "The Crown of Eldoria",
        "season": "Spring 2026",
        "director": "Eleanor Vance",
        "status": "Active",
        "start_date": "2026-01-15",
        "end_date": "2026-05-30",
    }
]

pd.DataFrame(productions).to_csv(DATASETS_DIR / "productions.csv", index=False)
print("✅ productions.csv created")

# =====================================================
# CAST & ROLES
# =====================================================

CAST = [
    ("Emma Johnson", "Queen Eleanor", "Principal", "M"),
    ("David Miller", "King Richard", "Principal", "L"),
    ("Sophia Wilson", "Princess Isabella", "Principal", "S"),
    ("Michael Brown", "Knight Commander", "Principal", "L"),
    ("Olivia Davis", "Court Wizard", "Supporting", "M"),
    ("James Moore", "Royal Guard", "Supporting", "L"),
    ("Charlotte Anderson", "Village Elder", "Supporting", "M"),
    ("Benjamin Thomas", "Messenger", "Supporting", "M"),
    ("Amelia Martin", "General Marcus", "Supporting", "L"),
    ("William Jackson", "Court Advisor", "Supporting", "M"),
    ("Mia White", "Royal Guard", "Ensemble", "M"),
    ("Daniel Harris", "Royal Guard", "Ensemble", "XL"),
    ("Harper Lewis", "Villager", "Ensemble", "S"),
    ("Lucas Walker", "Villager", "Ensemble", "M"),
    ("Evelyn Hall", "Villager", "Ensemble", "S"),
    ("Henry Allen", "Knight", "Ensemble", "L"),
    ("Abigail Young", "Noblewoman", "Ensemble", "M"),
    ("Alexander King", "Nobleman", "Ensemble", "L"),
    ("Ella Wright", "Palace Servant", "Ensemble", "S"),
    ("Jacob Scott", "Merchant", "Ensemble", "XL"),
]

role_map: dict[str, int] = {}
roles = []
for _, role_name, role_type, _ in CAST:
    if role_name not in role_map:
        role_id = len(roles) + 1
        role_map[role_name] = role_id
        roles.append({
            "role_id": role_id,
            "production_id": 1,
            "role_name": role_name,
            "role_type": role_type,
            "description": f"{role_type} character in The Crown of Eldoria",
        })

pd.DataFrame(roles).to_csv(DATASETS_DIR / "roles.csv", index=False)
print("✅ roles.csv created")

# =====================================================
# PERFORMERS
# =====================================================

performers = []
for idx, (name, role, _, size) in enumerate(CAST, start=1):
    performers.append({
        "performer_id": idx,
        "performer_name": name,
        "role_id": role_map[role],
        "role_name": role,
        "size": size,
        "experience_level": random.choice(["Beginner", "Intermediate", "Advanced"]),
        "contact_email": f"{name.lower().replace(' ', '.')}@theatre.org",
        "availability_status": "Available",
    })

pd.DataFrame(performers).to_csv(DATASETS_DIR / "performers.csv", index=False)
print("✅ performers.csv created")

# =====================================================
# COSTUMES
# =====================================================

costumes = [
    (1, "Royal Velvet Gown", "Gown", "M"),
    (2, "Queen's Diamond Tiara", "Accessory", "M"),
    (3, "King's Ceremonial Robe", "Robe", "L"),
    (4, "Royal Court Cape", "Cape", "L"),
    (5, "Black Battle Armor", "Armor", "L"),
    (6, "Silver Knight Uniform", "Uniform", "L"),
    (7, "Wizard Robe of Arcania", "Robe", "M"),
    (8, "Golden Crown", "Accessory", "M"),
    (9, "Crimson Noble Dress", "Gown", "S"),
    (10, "Royal Messenger Uniform", "Uniform", "M"),
    (11, "Village Elder Cloak", "Cape", "M"),
    (12, "Battlefield Commander Armor", "Armor", "L"),
    (13, "Golden Festival Outfit", "Gown", "S"),
    (14, "Traveler's Cloak", "Cape", "M"),
    (15, "Ceremonial Guard Uniform", "Uniform", "L"),
    (16, "Emerald Court Robe", "Robe", "M"),
    (17, "Knight Tournament Armor", "Armor", "XL"),
    (18, "Dark Forest Cape", "Cape", "M"),
    (19, "Ceremonial Boots", "Accessory", "L"),
    (20, "Royal Silk Jacket", "Jacket", "M"),
]

costume_rows = []
for costume_id, costume_name, category, default_size in costumes:
    status = (
        "Available"
        if costume_id in (1, 2)
        else random.choice([
            "Available",
            "Available",
            "Available",
            "Available",
            "In Use",
            "Missing",
            "Repair",
        ])
    )
    if status == "Repair":
        condition = random.choice(["Fair", "Damaged"])
    elif status == "Missing":
        condition = "Fair"
    else:
        condition = random.choice(["New", "Good", "Good"])

    costume_rows.append({
        "costume_id": costume_id,
        "asset_tag": f"COS-{costume_id:04d}",
        "costume_name": costume_name,
        "category": category,
        "size": default_size if costume_id <= 5 else random.choice(["S", "M", "L", "XL"]),
        "color": random.choice(["Red", "Blue", "Black", "White", "Gold", "Silver", "Green", "Purple"]),
        "condition_grade": condition,
        "status": status,
        "storage_location": f"Wardrobe Room {random.randint(1, 3)}",
        "estimated_value": random.randint(150, 2000),
    })

pd.DataFrame(costume_rows).to_csv(DATASETS_DIR / "costumes.csv", index=False)
print("✅ costumes.csv created")

# =====================================================
# SCENES
# =====================================================

scene_names = [
    "Act I - Royal Court",
    "Act I - Kingdom Gate",
    "Act I - Village Square",
    "Act II - Secret Council",
    "Act II - Royal Chambers",
    "Act II - Dark Forest",
    "Act III - Battlefield",
    "Act III - Castle Courtyard",
    "Act III - Victory Celebration",
    "Finale - Coronation Ceremony",
]

scenes = []
for i, scene in enumerate(scene_names, start=1):
    scenes.append({
        "scene_id": i,
        "production_id": 1,
        "act_number": ((i - 1) // 3) + 1,
        "scene_order": i,
        "scene_name": scene,
        "duration_minutes": random.randint(8, 20),
        "quick_change_required": random.choice(["Yes", "No"]),
    })

pd.DataFrame(scenes).to_csv(DATASETS_DIR / "scenes.csv", index=False)
print("✅ scenes.csv created")

# =====================================================
# ASSIGNMENTS
# =====================================================

assignments = []
assignment_id = 1
performer_role_id = {p["performer_id"]: p["role_id"] for p in performers}


def add_assignment(performer_id: int, costume_id: int, scene_id: int, status: str = "Fitted", notes: str = "") -> None:
    global assignment_id
    assignments.append({
        "assignment_id": assignment_id,
        "performer_id": performer_id,
        "costume_id": costume_id,
        "scene_id": scene_id,
        "role_id": performer_role_id[performer_id],
        "assignment_status": status,
        "assignment_date": "2026-01-01",
        "notes": notes or "Primary scene wardrobe assignment",
    })
    assignment_id += 1


# Queen Eleanor
for scene_id in [1, 4, 5, 10]:
    add_assignment(1, 1, scene_id, "Fitted")
add_assignment(1, 2, 10, "Fitted", "Coronation tiara")

# King Richard
for scene_id in [1, 4, 7, 10]:
    add_assignment(2, 3, scene_id, "Fitted")

# Princess Isabella
for scene_id in [1, 5, 8, 10]:
    add_assignment(3, 9, scene_id, "Fitted")

# Knight Commander
for scene_id in [7, 8, 9]:
    add_assignment(4, 5, scene_id, "Assigned")

# Remaining cast
for performer_id in range(5, 21):
    chosen_costume = random.randint(6, 20)
    chosen_scenes = random.sample(range(1, 11), random.randint(2, 4))
    for scene_id in chosen_scenes:
        add_assignment(
            performer_id,
            chosen_costume,
            scene_id,
            random.choice(["Assigned", "Fitted"]),
        )

pd.DataFrame(assignments).to_csv(DATASETS_DIR / "assignments.csv", index=False)
print("✅ assignments.csv created")

# =====================================================
# ALTERATIONS
# =====================================================

alteration_types = [
    "Sleeve Adjustment",
    "Hem Repair",
    "Button Replacement",
    "Size Adjustment",
    "Zipper Replacement",
    "Color Touch-up",
]

tailors = [
    "Sarah Mitchell",
    "Mary Thompson",
    "Rebecca Moore",
    "Anna Wilson",
    "Emily Carter",
]

alterations = []
for i in range(1, 21):
    costume_id = random.randint(1, 20)
    matching_performers = [a["performer_id"] for a in assignments if a["costume_id"] == costume_id]
    fitted_performer = random.choice(matching_performers) if matching_performers else random.randint(1, 20)
    alterations.append({
        "alteration_id": i,
        "costume_id": costume_id,
        "performer_id": fitted_performer,
        "alteration_date": f"2026-04-{random.randint(1, 28):02d}",
        "tailor_name": random.choice(tailors),
        "alteration_type": random.choice(alteration_types),
        "status": random.choice(["Completed", "Completed", "Completed", "In Progress"]),
        "cost": round(random.uniform(20.0, 145.0), 2),
        "remarks": f"Completed alteration #{i}",
    })

pd.DataFrame(alterations).to_csv(DATASETS_DIR / "alterations.csv", index=False)
print("✅ alterations.csv created")

# =====================================================
# INVENTORY LOG
# =====================================================

inventory_logs = []
log_id = 1
for costume in costume_rows:
    inventory_logs.append({
        "log_id": log_id,
        "costume_id": costume["costume_id"],
        "action_type": "Audit",
        "previous_status": "Available",
        "new_status": "Available",
        "action_date": "2026-01-10",
        "performed_by": "Wardrobe Supervisor",
        "notes": f"Initial stock audit in {costume['storage_location']}",
    })
    log_id += 1
    if costume["status"] == "Missing":
        inventory_logs.append({
            "log_id": log_id,
            "costume_id": costume["costume_id"],
            "action_type": "Marked Missing",
            "previous_status": "Available",
            "new_status": "Missing",
            "action_date": "2026-04-15",
            "performed_by": "Stage Manager",
            "notes": "Not found on rack after dress rehearsal",
        })
        log_id += 1
    elif costume["status"] == "Repair":
        inventory_logs.append({
            "log_id": log_id,
            "costume_id": costume["costume_id"],
            "action_type": "Repair Sent",
            "previous_status": "Available",
            "new_status": "Repair",
            "action_date": "2026-04-18",
            "performed_by": "Wardrobe Assistant",
            "notes": "Sent to tailoring workshop for repair",
        })
        log_id += 1
    elif costume["status"] == "In Use":
        inventory_logs.append({
            "log_id": log_id,
            "costume_id": costume["costume_id"],
            "action_type": "Check-Out",
            "previous_status": "Available",
            "new_status": "In Use",
            "action_date": "2026-04-20",
            "performed_by": "Wardrobe Assistant",
            "notes": "Checked out for stage rehearsal",
        })
        log_id += 1

pd.DataFrame(inventory_logs).to_csv(DATASETS_DIR / "inventory_log.csv", index=False)
print("✅ inventory_log.csv created")

# =====================================================
# CONTINUITY REVIEWS
# =====================================================

continuity_reviews = []
seen_pairs: set[tuple[int, int]] = set()
review_id = 1
costume_status_by_id = {c["costume_id"]: c["status"] for c in costume_rows}

for a in assignments:
    pair = (a["performer_id"], a["scene_id"])
    if pair in seen_pairs:
        continue
    seen_pairs.add(pair)
    c_status = costume_status_by_id[a["costume_id"]]
    review_status = "Flagged" if c_status in ("Missing", "Repair") else "Verified"
    note = (
        f"Costume currently marked {c_status}"
        if review_status == "Flagged"
        else "Verified against scene breakdown"
    )
    continuity_reviews.append({
        "review_id": review_id,
        "performer_id": a["performer_id"],
        "scene_id": a["scene_id"],
        "expected_costume_id": a["costume_id"],
        "review_status": review_status,
        "reviewed_by": "Continuity Lead",
        "review_date": "2026-04-22",
        "notes": note,
    })
    review_id += 1

pd.DataFrame(continuity_reviews).to_csv(DATASETS_DIR / "continuity_reviews.csv", index=False)
print("✅ continuity_reviews.csv created")

# =====================================================
# SUMMARY
# =====================================================

print("\n==================================")
print("THEATRE DATASET GENERATED")
print("==================================")
print(f"Productions       : {len(productions)}")
print(f"Roles             : {len(roles)}")
print(f"Performers        : {len(performers)}")
print(f"Costumes          : {len(costume_rows)}")
print(f"Scenes            : {len(scenes)}")
print(f"Assignments       : {len(assignments)}")
print(f"Alterations       : {len(alterations)}")
print(f"Inventory Logs    : {len(inventory_logs)}")
print(f"Continuity Reviews: {len(continuity_reviews)}")
print("==================================")
