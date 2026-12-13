"""Generate synthetic maintenance documents from the ground truth cases.

Facts are deliberately split across documents so that multi-hop questions
need more than one retrieval step:
  - work orders mention the machine, part and lot, but not the supplier
  - supplier notes mention the supplier and lot, but not the machine
"""
import json
import random
import shutil
from pathlib import Path

import yaml

random.seed(7)
OUT = Path("data/synthetic")
SYMPTOMS = {
    "TWF": "tool wear reading above 200 min, poor surface finish, then the tool stopped cutting",
    "HDF": "process temperature rose close to air temperature and the spindle slowed down",
    "PWF": "power draw went outside the normal range and the drive threw faults",
    "OSF": "torque spike combined with high tool wear, load alarm triggered",
}

if OUT.exists():
    for child in OUT.iterdir():
        if child.name == ".gitkeep":
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()
            
manifest = {}


def machine_variant(mid):
    """Return a noisy spelling of the machine ID, e.g. CNC-02 -> 'CNC Machine 2'."""
    n = int(mid.split("-")[1])
    return random.choice([f"CNC-{n:02d}", f"CNC {n:02d}", f"CNC Machine {n}", f"cnc{n}"])


def typo(text, p=0.012):
    """Randomly drop letters from prose. Never applied to IDs or part numbers."""
    return "".join(c for c in text if not (c.isalpha() and random.random() < p))


def date():
    return f"2026-{random.randint(1, 11):02d}-{random.randint(1, 28):02d}"


def write(rel, text, case_id, role):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    manifest[rel.replace("\\", "/")] = {"case_id": case_id, "role": role}


cases = [
    yaml.safe_load(f.read_text(encoding="utf-8"))
    for f in sorted(Path("eval/cases").glob("GT-*.yaml"))
]

# 1. Manuals: generic, one per failure mode
seen = set()
for c in cases:
    m = c["failure_mode"]
    if m in seen:
        continue
    seen.add(m)
    steps = "\n".join(f"{i + 1}. {s}" for i, s in enumerate(c["correct_fix"]))
    write(
        f"manuals/manual_{m}.md",
        f"# Maintenance Manual: {m} failures\n\n"
        f"Typical symptoms: {SYMPTOMS[m]}.\n\n"
        f"Common cause: {c['root_cause']}\n\n"
        f"## Recommended procedure\n{steps}\n",
        c["case_id"],
        "manual",
    )

# 2. Case-specific documents
for i ,c in enumerate(cases):
    cid, m = c["case_id"], c["failure_mode"]
    lot = f"B-{100 + i}" 
    part_line = (
        f"Part replaced: {c['affected_part']}, lot {lot}"
        if c["needs_new_part"]
        else "No part replaced."
    )

    # Work orders: no supplier name on purpose
    for mid in c["machine_ids"]:
        v = machine_variant(mid)
        write(
            f"work_orders/WO_{cid}_{mid}.md",
            f"# Work Order\nDate: {date()}\nMachine: {v}\n"
            f"Reported symptom: {typo(SYMPTOMS[m])}\n"
            f"Action taken: {typo('; '.join(c['correct_fix']))}\n{part_line}\n",
            cid,
            "work_order",
        )

    # Supplier note: no machine name on purpose
    if c["needs_new_part"]:
        write(
            f"supplier_notes/lot_{lot}_{cid}.md",
            f"# Supplier Quality Note\nSupplier: {c['supplier']}\n"
            f"Item: {c['affected_part']}, lot {lot}\n"
            "Status: early failures reported, quarantine recommended.\n",
            cid,
            "supplier_note",
        )

    # Technician log: mentions the distractor, sometimes ruled out, sometimes not
    v = machine_variant(c["machine_ids"][0])
    tail = " Ruled out after inspection." if random.random() < 0.5 else ""
    write(
        f"logs/log_{cid}.md",
        f"# Technician Log\nMachine: {v}\n"
        f"Observed: {typo(SYMPTOMS[m])}.\n"
        f"Initial suspicion: {typo(c['distractor'])}.{tail}\n",
        cid,
        "tech_log",
    )

(OUT / "_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(f"{len(manifest)} documents written to {OUT}")