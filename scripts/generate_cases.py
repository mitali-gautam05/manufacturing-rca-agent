import random
import yaml
from pathlib import Path
from ucimlrepo import fetch_ucirepo

random.seed(42)  # same cases har baar, reproducible
OUT = Path("eval/cases")
OUT.mkdir(parents=True, exist_ok=True)

# --- Catalog: ye tum apne hisaab se badal sakti ho ---
CATALOG = {
    "TWF": dict(
        cause="Cutting insert jaldi ghis gaya (kharab batch).",
        part="Cutting insert (CI-2207)", supplier="Kestrel Tooling",
        needs_part=True,
        fix=["Power off + lockout", "Insert replace", "Batch quarantine", "Test cut"],
        distractor="Operator ne galat feed rate set kiya"),
    "HDF": dict(
        cause="Coolant pump impeller ghis gaya, heat dissipate nahi hui.",
        part="Coolant pump impeller (CP-1102)", supplier="Apex Fluid Systems",
        needs_part=True,
        fix=["Power off + lockout", "Coolant drain", "Impeller replace", "Flow test"],
        distractor="Ambient temperature zyada hai"),
    "PWF": dict(
        cause="Spindle drive ko unstable supply mil rahi hai.",
        part="Spindle drive (SD-3305)", supplier="Voltra Drives",
        needs_part=True,
        fix=["Power off + lockout", "Supply voltage check", "Drive replace", "Load test"],
        distractor="Controller software bug"),
    "OSF": dict(
        cause="Heavy job mein tool wear x torque limit se upar gaya.",
        part=None, supplier=None, needs_part=False,
        fix=["Job parameters kam karo", "Tool timely badlo"],
        distractor="Spindle bearing kharab hai"),
}
N_PER_MODE = 12
MACHINES = [f"CNC-{i:02d}" for i in range(1, 11)]

# --- Real dataset load ---
df = fetch_ucirepo(id=601).data.original
df.columns = [c.split(" [")[0].strip() for c in df.columns]  # units hatao
print("Columns:", df.columns.tolist())  # pehli baar dekh lena ki naam sahi hain

n = 0
for mode, c in CATALOG.items():
    rows = df[df[mode] == 1].sample(N_PER_MODE, random_state=42)
    for k, (idx, r) in enumerate(rows.iterrows()):
        n += 1
        multi = mode == "TWF" and k % 3 == 0       # har 3rd TWF multi-hop
        machines = random.sample(MACHINES, 2 if multi else 1)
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
            "difficulty": "multi-hop" if multi else ("ambiguous" if mode == "OSF" else "easy"),
            "distractor": c["distractor"],
        }
        (OUT / f"{case['case_id']}.yaml").write_text(
            yaml.safe_dump(case, sort_keys=False, allow_unicode=True), encoding="utf-8")
print(f"{n} cases written to {OUT}")