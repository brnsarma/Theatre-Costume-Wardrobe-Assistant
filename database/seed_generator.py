import pandas as pd
from pathlib import Path
import random

# =====================================================
# Configuration
# =====================================================

random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
DATASETS_DIR = BASE_DIR / "datasets"

DATASETS_DIR.mkdir(exist_ok=True)

# =====================================================
# CAST
# =====================================================

CAST = [

    ("Emma Johnson", "Queen Eleanor"),
    ("David Miller", "King Richard"),
    ("Sophia Wilson", "Princess Isabella"),
    ("Michael Brown", "Knight Commander"),
    ("Olivia Davis", "Court Wizard"),
    ("James Moore", "Royal Guard"),
    ("Charlotte Anderson", "Village Elder"),
    ("Benjamin Thomas", "Messenger"),
    ("Amelia Martin", "General Marcus"),
    ("William Jackson", "Court Advisor"),

    ("Mia White", "Royal Guard"),
    ("Daniel Harris", "Royal Guard"),
    ("Harper Lewis", "Villager"),
    ("Lucas Walker", "Villager"),
    ("Evelyn Hall", "Villager"),
    ("Henry Allen", "Knight"),
    ("Abigail Young", "Noblewoman"),
    ("Alexander King", "Nobleman"),
    ("Ella Wright", "Palace Servant"),
    ("Jacob Scott", "Merchant")
]

# =====================================================
# PERFORMERS
# =====================================================

performers = []

for idx, (name, role) in enumerate(CAST, start=1):

    performers.append({

        "performer_id": idx,
        "performer_name": name,
        "role_name": role,
        "experience_level": random.choice(
            ["Beginner", "Intermediate", "Advanced"]
        ),
        "contact_email":
        f"{name.lower().replace(' ','.')}@theatre.org",
        "availability_status": "Available"
    })

pd.DataFrame(
    performers
).to_csv(
    DATASETS_DIR / "performers.csv",
    index=False
)

print("✅ performers.csv created")

# =====================================================
# COSTUMES
# =====================================================

costumes = [

    (1, "Royal Velvet Gown", "Gown"),
    (2, "Queen's Diamond Tiara", "Accessory"),
    (3, "King's Ceremonial Robe", "Robe"),
    (4, "Royal Court Cape", "Cape"),
    (5, "Black Battle Armor", "Armor"),
    (6, "Silver Knight Uniform", "Uniform"),
    (7, "Wizard Robe of Arcania", "Robe"),
    (8, "Golden Crown", "Accessory"),
    (9, "Crimson Noble Dress", "Gown"),
    (10, "Royal Messenger Uniform", "Uniform"),
    (11, "Village Elder Cloak", "Cape"),
    (12, "Battlefield Commander Armor", "Armor"),
    (13, "Golden Festival Outfit", "Gown"),
    (14, "Traveler's Cloak", "Cape"),
    (15, "Ceremonial Guard Uniform", "Uniform"),
    (16, "Emerald Court Robe", "Robe"),
    (17, "Knight Tournament Armor", "Armor"),
    (18, "Dark Forest Cape", "Cape"),
    (19, "Ceremonial Boots", "Accessory"),
    (20, "Royal Silk Jacket", "Jacket")
]

costume_rows = []

for costume in costumes:

    costume_rows.append({

        "costume_id": costume[0],
        "costume_name": costume[1],
        "category": costume[2],

        "size": random.choice(
            ["S", "M", "L", "XL"]
        ),

        "color": random.choice([
            "Red",
            "Blue",
            "Black",
            "White",
            "Gold",
            "Silver",
            "Green",
            "Purple"
        ]),

        "status": random.choice([
            "Available",
            "Available",
            "Available",
            "Available",
            "Available",
            "Missing",
            "Repair"
        ]),

        "storage_location":
        f"Wardrobe Room {random.randint(1,3)}",

        "estimated_value":
        random.randint(150,2000)
    })

pd.DataFrame(
    costume_rows
).to_csv(
    DATASETS_DIR / "costumes.csv",
    index=False
)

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
    "Finale - Coronation Ceremony"
]

scenes = []

for i, scene in enumerate(
    scene_names,
    start=1
):

    scenes.append({

        "scene_id": i,

        "act_number":
        ((i - 1) // 3) + 1,

        "scene_name":
        scene,

        "duration_minutes":
        random.randint(8,20),

        "quick_change_required":
        random.choice([
            "Yes",
            "No"
        ])
    })

pd.DataFrame(
    scenes
).to_csv(
    DATASETS_DIR / "scenes.csv",
    index=False
)

print("✅ scenes.csv created")

# =====================================================
# ASSIGNMENTS
# =====================================================

assignments = []

assignment_id = 1

# Queen Eleanor

for scene_id in [1, 4, 5, 10]:

    assignments.append({

        "assignment_id": assignment_id,
        "performer_id": 1,
        "costume_id": 1,
        "scene_id": scene_id,
        "assignment_date": "2026-01-01"
    })

    assignment_id += 1

assignments.append({
    "assignment_id": assignment_id,
    "performer_id": 1,
    "costume_id": 2,
    "scene_id": 10,
    "assignment_date": "2026-01-01"
})

assignment_id += 1

# King Richard

for scene_id in [1, 4, 7, 10]:

    assignments.append({

        "assignment_id": assignment_id,
        "performer_id": 2,
        "costume_id": 3,
        "scene_id": scene_id,
        "assignment_date": "2026-01-01"
    })

    assignment_id += 1

# Princess

for scene_id in [1, 5, 8, 10]:

    assignments.append({

        "assignment_id": assignment_id,
        "performer_id": 3,
        "costume_id": 9,
        "scene_id": scene_id,
        "assignment_date": "2026-01-01"
    })

    assignment_id += 1

# Knight Commander

for scene_id in [7, 8, 9]:

    assignments.append({

        "assignment_id": assignment_id,
        "performer_id": 4,
        "costume_id": 5,
        "scene_id": scene_id,
        "assignment_date": "2026-01-01"
    })

    assignment_id += 1

# Remaining cast

for performer_id in range(5, 21):

    chosen_costume = random.randint(
        6,
        20
    )

    chosen_scenes = random.sample(
        range(1,11),
        random.randint(2,4)
    )

    for scene_id in chosen_scenes:

        assignments.append({

            "assignment_id":
            assignment_id,

            "performer_id":
            performer_id,

            "costume_id":
            chosen_costume,

            "scene_id":
            scene_id,

            "assignment_date":
            "2026-01-01"
        })

        assignment_id += 1

pd.DataFrame(
    assignments
).to_csv(
    DATASETS_DIR / "assignments.csv",
    index=False
)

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
    "Color Touch-up"
]

tailors = [

    "Sarah Mitchell",
    "Mary Thompson",
    "Rebecca Moore",
    "Anna Wilson",
    "Emily Carter"
]

alterations = []

for i in range(1,21):

    alterations.append({

        "alteration_id": i,

        "costume_id":
        random.randint(1,20),

        "alteration_date":
        f"2026-04-{random.randint(1,28):02d}",

        "tailor_name":
        random.choice(tailors),

        "alteration_type":
        random.choice(alteration_types),

        "remarks":
        f"Completed alteration #{i}"
    })

pd.DataFrame(
    alterations
).to_csv(
    DATASETS_DIR / "alterations.csv",
    index=False
)

print("✅ alterations.csv created")

# =====================================================
# SUMMARY
# =====================================================

print("\n==================================")
print("THEATRE DATASET GENERATED")
print("==================================")
print(f"Performers : {len(performers)}")
print(f"Costumes   : {len(costume_rows)}")
print(f"Scenes     : {len(scenes)}")
print(f"Assignments: {len(assignments)}")
print(f"Alterations: {len(alterations)}")
print("==================================")