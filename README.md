# Manufacturing RCA Agent

Agentic root-cause analysis for manufacturing: RAG + knowledge graph + streaming anomaly detection + multi-agent investigation.

> **Note:** All data is simulated or from public datasets. This is not deployed in a real plant.

## Status
Phase 0: scaffold and contracts. See `docs/`.

## Quick start
    docker compose up -d

# Data sources

| Dataset | Used for | License | Status |
|---|---|---|---|
| AI4I 2020 (UCI, id=601) | Sensor stream, failure labels | CC BY 4.0 | Core |
| Synthetic documents | Manuals, SOPs, work orders, supplier notes | Self-generated | Core |
| MVTec AD (3-4 categories) | Defect image evidence | CC BY-NC-SA 4.0 (non-commercial) | Tier 2 |
| Self-recorded clips | Video/audio observations | Own | Tier 3 |
| NASA C-MAPSS / milling | Degradation (optional) | Check source | Tier 4 |

## Notes
- Machine IDs (CNC-01..10) are assigned by us; AI4I has no machine identity.
- Image and video evidence are assigned to cases manually, not from one physical machine.
- No real plant data. No real suppliers or contact numbers.