# Results log

## v0 / v1: invalid benchmark (do not compare against)
- Question contained only the machine ID, so many sibling documents were equally valid.
- Manuals were counted as required evidence for case-specific questions.
- Diagnosis: ranks of expected work order were 38-91 for machine-only queries, 1-3 once the symptom was added.

## v2: vector-only baseline (bge-small, K=5, one file = one chunk)
- cause: n= 48  full-evidence=0.56  recall=0.56
- supplier: n= 36  full-evidence=0.00  recall=0.15
- multi-hop: n=  4  full-evidence=0.00  recall=0.00
- procedure: n=  4  full-evidence=1.00  recall=1.00
- Known limits: templated documents, paraphrased alert phrases written by us, multi-hop n=4.