"""Generate ground truth cases from the AI4I 2020 dataset.

Each case is anchored to one real dataset row that has exactly one failure mode,
so the planted root cause is unambiguous.
"""
import random
from pathlib import Path

import yaml
from ucimlrepo import fetch_ucirepo

random.seed(42)  # reproducible: same cases on every run
OUT = Path("eval/cases")
OUT.mkdir(parents=True, exist_ok=True)

# Catalog: one entry per failure mode. Edit freely.
CATALOG = {
    "TWF": {
        "cause": "Cutting insert wore out early because of a defective lot.",
        "part": "Cutting insert (CI-2207)",
        "supplier": "Kestrel Tooling",
        "needs_part": True,
        "fix": ["Power off and lock out", "Replace insert", "Quarantine the lot", "Run test cut"],
        "distractor": "Operator set the wrong feed rate",
    },
    "HDF": {
        "cause": "Coolant pump impeller worn down, so heat was not dissipated.",
        "part": "Coolant pump impeller (CP-1102)",
        "supplier": "Apex Fluid Systems",
        "needs_part": True,
        "fix": ["Power off and lock out", "Drain coolant", "Replace impeller", "Run flow test"],
        "distractor": "Ambient temperature is too high",
    },
    "PWF": {
        "cause": "Spindle drive is receiving an unstable power supply.",
        "part": "Spindle drive (SD-3305)",
        "supplier": "Voltra Drives",
        "needs_part": True,
        "fix": ["Power off and lock out", "Check supply voltage", "Replace drive", "Run load test"],
        "distractor": "Controller software bug",
    },
    "OSF": {
        "cause": "Heavy job pushed tool wear x torque above the overstrain limit.",
        "part": None,
        "supplier": None,
        "needs_part": False,
        "fix": ["Reduce job parameters", "Change tool on schedule"],
        "distractor": "Spindle bearing is faulty",
    },
}

N_PER_MODE = 12
MODES = ["TWF", "HDF", "PWF", "OSF", "RNF"]
MACHINES = [f"CNC-{i:02d}" for i in range(1, 11)]

# Load the dataset and strip units from column names
df = fetch_ucirepo(id=601).data.original
df.columns = [c.split(" [")[0].strip() for c in df.columns]

# Keep only rows with exactly one failure mode
single = df[df[MODES].sum(axis=1) == 1]

n = 0
for mode, c in CATALOG.items():
    rows = single[single[mode] == 1].sample(N_PER_MODE, random_state=42)
    for k, (idx, r) in enumerate(rows.iterrows()):
        n += 1
        multi = mode == "TWF" and k % 3 == 0  # every third TWF case is multi-hop
        machines = random.sample(MACHINES, 2 if multi else 1)
        if multi:
            difficulty = "multi-hop"
        elif mode == "OSF":
            difficulty = "ambiguous"
        else:
            difficulty = "easy"
        case = {
            "case_id": f"GT-{n:03d}",
            "machine_ids": machines,
            "failure_mode": mode,
            "dataset_row": int(idx),
            "sensor_signature": {
                "air_temp": float(r["Air temperature"]),
                "process_temp": float(r["Process temperature"]),
                "rpm": float(r["Rotational speed"]),
                "torque": float(r["Torque"]),
                "tool_wear": float(r["Tool wear"]),
            },
            "root_cause": c["cause"],
            "affected_part": c["part"],
            "supplier": c["supplier"],
            "needs_new_part": c["needs_part"],
            "correct_fix": c["fix"],
            "difficulty": difficulty,
            "distractor": c["distractor"],
        }
        path = OUT / f"{case['case_id']}.yaml"
        path.write_text(yaml.safe_dump(case, sort_keys=False, allow_unicode=True), encoding="utf-8")

print(f"{n} cases written to {OUT}")