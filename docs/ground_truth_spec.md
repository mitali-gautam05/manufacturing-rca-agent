# Ground Truth Spec (v0.1)

Every case has one "Card" . Documents, graph and sensor data will generate from here itself.

## Card format
- case_id: GT-001
- machine_id: CNC-03
- failure_mode: (AI4I code: TWF / HDF / PWF / OSF)
- root_cause: Truth in one line 
- sensor_signature: Which signal in what range
- affected_part: part name + part_number
- supplier: synthetic supplier
- correct_fix: step-by-step (safety pehle)
- needs_new_part: yes/no
- planted_in: In which document the cause has written .
- difficulty: easy / multi-hop / ambiguous
- distractor: one wrong but plausible cause (to confuse the agent)

## Rules
1. Fake naam, fake contact. no real supplier/number.
2. Every case has one distractor, otherwise eval will be easy.
3. Agent cannot see Ground truth fields , only eval can see.

