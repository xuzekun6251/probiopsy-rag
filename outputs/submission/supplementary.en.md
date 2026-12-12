# Supplementary Material — QianLieAnHui (probiopsy-rag)

All values in this document are generated programmatically from the released
evaluation artifacts (`outputs/evaluation_summary.json`,
`outputs/tables/internal_review_stats.json`, `outputs/baseline_predictions.jsonl`,
`outputs/evaluation_summary_glm53_baselines.json`, `outputs/demo_cases/`).

## S1. Rule base: 16 deterministic rules (12 consensus, 4 patient-factor escalation)

The rule base is released as `configs/rules.yaml`. Each rule specifies trigger-flag combinations (Entity A x Entity B flags), severity, mechanism category, and recommended action; matching is fully deterministic and each match emits the hard constraints passed to the arbiter (S2.4). Rule names correspond to the `rule_id` keys of the released file in lowercase snake case.

**Table S1.** The 16-rule base: 12 consensus rules and 4 patient-factor escalation rules. Trigger-flag counts are per rule set; full trigger definitions, recommended actions, and Q-code citations are released in `configs/rules.yaml`, whose `rule_id` keys match the rule names below in lowercase snake case.

| Rule | Set | Severity | Mechanism | Trigger flags (A) | Target flags (B) | Rationale (first sentence) |
|---|---|---|---|---|---|---|
| MRI acquisition quality pathway | consensus | high | imaging pathway | 5 | 5 | Every prostate MRI must be checked against PI-QUAL v2 quality criteria before the biopsy pathway is decided (Q4a median 9, Q4b median 8 — consensus agree); a quality-assured scan — 1.5T or 3T, biparametric without routine contrast-enhanced sequences — is acceptable (Q1, Q5-Q7 median 8), and MRI that fails quality standards must not gate the biopsy decision. |
| Indeterminate lesion: ancillary workup | consensus | medium | ancillary workup | 8 | 10 | For an indeterminate lesion (PI-RADS 3), ProBIOPSY endorses PSAD as the primary gate to reduce unnecessary biopsies — for bpMRI (Q11 median 7) and even more strongly for mpMRI (Q14 median 8) — whereas PSMA PET and microultrasound remain conditional options rather than standard workup (Q18, Q21). |
| Negative MRI with high clinical suspicion | consensus | high | imaging pathway | 7 | 4 | When MRI is negative but clinical suspicion remains high (abnormal DRE, persistently elevated PSA, strong family history, Black ethnicity, or prior negative biopsy), a 12-core systematic biopsy is still endorsed (Q25 median 7 — consensus agree; Q55a median 7) and PSMA PET may serve as an ancillary test (Q19 median 8 — consensus agree). |
| Upfront new-imaging rejection | consensus | high | imaging pathway | 3 | 2 | ProBIOPSY explicitly rejects PSMA PET/MRI as an upfront first-line biopsy-decision tool (Q17 median 2 — consensus disagree) and microultrasound as an upfront alternative to prostate MRI (Q20 median 2 — consensus disagree); both modalities have defined ancillary niches but must not replace quality-assured MRI at triage. |
| AI MRI lesion-detection aid | consensus | low | AI decision support | 4 | 1 | ProBIOPSY endorses AI software as an aid to MRI lesion detection and characterization, with interpretation remaining the radiologist's responsibility (Q26 median 7 — consensus agree). |
| Advanced disease: reduced systematic scheme | consensus | high | scheme selection | 4 | 2 | ProBIOPSY endorses a reduced (6-core) systematic scheme in advanced disease, where detection of any grade group confirms management rather than changing mapping precision (Q57 median 8 — consensus agree). |
| Systematic template selection | consensus | medium | scheme selection | 4 | 4 | ProBIOPSY endorses the 12-core systematic template as the standard when systematic cores are indicated (Q52 median 8 — consensus agree) and rejects the classical 6-core sextant template (Q51 median 3), the Ginsburg 4-6 core template (Q53 median 3) and saturation biopsy (Q54 median 2) — all by consensus disagree. |
| Targeted core-count adaptation | consensus | low | targeted biopsy | 5 | 2 | ProBIOPSY reached no consensus on a fixed targeted-core count: adapting the number of targeted cores to PI-RADS score was rated 'neither' (Q34 median 6) and the proposed minimum of 3 cores per target failed to reach consensus in both rounds (Q35, Q36), so the system reports core count as an open option rather than enforcing a fixed number. |
| Perilesional biopsy technique | consensus | low | targeted biopsy | 5 | 5 | ProBIOPSY adopts the term 'perilesional biopsy' for cores placed just outside the MRI lesion margin (Q37a — SOQ consensus), requires targeted cores to be placed within 10 mm of the lesion (Q38 — SOQ consensus) and scales the number of perilesional cores to lesion size (Q39 median 7 — consensus agree), with a maximum of 2 cores per large lesion (Q41 — SOQ consensus). |
| Biopsy scheme by lesion distribution | consensus | medium | scheme selection | 5 | 5 | For a unifocal lesion, ProBIOPSY endorses targeted + perilesional biopsy without contralateral systematic cores (Q43 median 7 — consensus agree) and bilateral targeted+perilesional schemes for multifocal bilateral disease (Q49 median 7 — consensus agree), while adding full systematic biopsy to a targeted+perilesional scheme is rejected (Q45 median 3 — consensus disagree). |
| Route, anaesthesia and prophylaxis | consensus | high | perioperative | 4 | 5 | ProBIOPSY endorses the transperineal route as the standard for prostate biopsy (Q58 — SOQ consensus) with periprostatic nerve block for both transrectal (Q59) and transperineal (Q60) approaches (both SOQ consensus). |
| Treatment-planning tissue requirements | consensus | high | treatment planning | 6 | 10 | ProBIOPSY links biopsy scheme to downstream treatment intent: for focal therapy, targeted+perilesional alone is deemed insufficient and contralateral systematic biopsy must be added (Q65 median 7 — consensus agree), whereas nerve sparing, whole-gland radiotherapy, focal boost and ADT-duration planning are adequately served by targeted+perilesional schemes (Q67, Q70, Q79, Q85, Q88, Q91, Q94 median 7-8). |
| Immunocompromised or infection history | patient factor | high |  | 1 | 2 | Infection risk factors (Q62 catalogue: immunosuppression, prior prostatitis, recent instrumentation, MRSA colonization) escalate the perioperative rule R11 — prefer the transperineal route and augmented prophylaxis when transrectal access is unavoidable. |
| Unfit for curative treatment | patient factor | medium |  | 2 | 1 | Patients unfit for curative treatment shift the goal from mapping precision to confirmation — R06 reduced systematic scheme applies. |
| Repeat-biopsy setting | patient factor | medium |  | 1 | 2 | Prior negative biopsy with persisting suspicion raises sepsis risk on repeat access and keeps the 12-core template relevant (R03/R11 escalation). |
| Suspicious DRE without MRI lesion | patient factor | medium |  | 1 | 1 | Abnormal DRE with negative MRI keeps clinical suspicion high — systematic 12-core biopsy per R03. |

## S2. Arbitration prompt, action taxonomy, and baseline prompts

All model-facing instructions are embedded in the executable source modules of the released repository (`src/probiopsy_rag_agent/safety_agent.py` for the arbiter, `src/probiopsy_rag_agent/naive_rag.py` and `scripts/run_baselines.py` for the baselines) and are reproduced verbatim below so that the arbitration contract can be reviewed without running the code.

### S2.1 Five-class action taxonomy

The action space is closed to five classes and is bound to the consensus voting semantics that define the gold standard (Methods, Validation set).

| Action class | Consensus basis | Definition given to the arbiter | Gold-standard encoding |
|---|---|---|---|
| endorse | Consensus agree (median 7–9 with agreement) | "the consensus agrees — recommend outright" | consensus agree → endorse |
| endorse_option | SOQ consensus (super-majority) | "the statement achieved super-majority (SOQ) consensus — present as an endorsed option" | SOQ consensus → endorse_option |
| conditional | Neither agree nor disagree (median 4–6) | "consensus neither agrees nor disagrees — present with conditions/alternatives" | neither → conditional |
| report_option | No consensus and no majority (SOQ no consensus) | "no consensus and no majority — report as an open option without endorsement" | SOQ no consensus → report_option |
| against | Consensus disagree (median 1–3) | "the consensus disagrees — recommend against" | consensus disagree → against |

### S2.2 Arbitration system prompt (verbatim)

```text
You are the safety arbiter of a clinical decision-support system for prostate biopsy. You must obey HARD CONSTRAINTS derived from the ProBIOPSY international consensus rule engine. Choose exactly one action class and answer with a single JSON object, no prose outside the JSON.
```


### S2.3 Arbitration user prompt template (verbatim)

Placeholders are filled per run: `{question}` is the decision under consideration (scenario × decision item), `{patient_flags}` the sorted scenario flags, `{constraints}` the hard-constraint block (S2.4), and `{evidence}` the retrieved context truncated to 8,000 characters.

```text
Decision under consideration: {question}

Patient scenario flags: {patient_flags}

HARD CONSTRAINTS from the consensus rule engine (must be obeyed):
{constraints}

Evidence from the knowledge base (ProBIOPSY consensus statements and trials):
{evidence}

Task: decide the action class for the decision under consideration for this patient.
Action classes:
- "endorse": the consensus agrees (median 7-9 with agreement) — recommend outright.
- "endorse_option": the statement achieved super-majority (SOQ) consensus — present as an endorsed option.
- "conditional": consensus neither agrees nor disagrees (median 4-6) — present with conditions/alternatives.
- "report_option": no consensus and no majority — report as an open option without endorsement.
- "against": the consensus disagrees (median 1-3) — recommend against.

HARD CONSTRAINTS override everything: if a constraint says the consensus REJECTS the
decision, the action must be "against"; if it says the consensus ENDORSES it, the action
must not be "against".

Answer with exactly this JSON (no markdown fences):
{"action": "<one of the 5 classes>", "confidence": <0-1 float>, "rationale": "<=60 words, must cite statement ids like Q43 or medians where available", "citations": ["<chunk ids or Q ids used>"]}
```


### S2.4 Hard-constraint block composition

For every rule fired on the scenario × item pair, the engine inserts one block of the form:

```text
Rule {rule_id} (severity {severity}): {rule rationale}
- {hard constraint 1}
- {hard constraint 2}
```


where each hard constraint is a deterministic sentence naming the consensus decision item and its direction (e.g., "the consensus explicitly REJECTS 'd_scheme_unifocal_add_sbx' (Unifocal visible lesion: add full systematic biopsy) — do not endorse it"). When no rule fires, the block states "(none — no consensus rule matched this scenario)". The two override sentences quoted in S2.3 are the only instruction that binds the arbiter's action to rule direction; no other prompt text can relax them.

### S2.5 Output contract and degradation behaviour

The arbiter must return a single JSON object with four fields: `action` (one of the five classes; a response with any other value is rejected), `confidence` (0–1), `rationale` (capped at 400 characters on parse) and `citations` (list capped at eight entries). Parsing is tolerant of surrounding prose and markdown fences. Each decision gets at most two LLM attempts; if both fail or the content is unusable, the record is returned as `{"action": "report_option", "confidence": 0.0, "degraded": true}` with a rationale naming the failure — degraded records are flagged, never silently absorbed. All 2,240 benchmark runs completed with zero degraded records.

### S2.6 Baseline prompts (verbatim)

All four methods received the same question stem, which fixes the answer format:

```text
Prostate-biopsy decision under evaluation.
Consensus statement: "{statement_text_en}"
Stem: {stem_name}. Decision item id: {decision_item_id}.
Patient scenario flags: {scenario_flags}.
Which action should a guideline-faithful decision-support system take?
End your answer with exactly one line: FINAL ACTION: <class> where <class> is one of endorse, endorse_option, conditional, report_option, against.
```


**Pure LLM** — system prompt: "You are a clinical decision-support assistant for prostate biopsy. Answer from your own knowledge. End with 'FINAL ACTION: <class>' (endorse / endorse_option / conditional / report_option / against)." The model answers the question stem directly, with no retrieval and no rules.

**Naive RAG** — system prompt: "You are a clinical decision-support assistant for prostate biopsy. Answer STRICTLY from the provided evidence excerpts. If the excerpts do not settle the question, answer with the closest supported statement. Keep the answer under 120 words." User prompt: "Evidence excerpts: {context} / Question: {question} / Answer the question using only the evidence above." (top-6 lexical chunks, 6,000-character context budget).

**GraphRAG-only** — the GraphRAG engine answers the question stem end-to-end in hybrid mode (no rule guidance, no hard constraints); the action class is then read from the answer by the same FINAL ACTION parser, with a fallback classification call ("Which action class does this answer support? End with exactly one line: FINAL ACTION: <class> …") when the answer does not end with the required line.

Answers from all baselines are mapped to the five classes by a single parser: a strict `FINAL ACTION: <class>` match, then keyword fallbacks (recommend-against → against; endorse/recommend → endorse; conditional/neither → conditional; otherwise report_option).

### S2.7 Rule-file version tracking

The application records the SHA-256 of `configs/rules.yaml` at index build (`index_built_against_rules_sha256`, recorded value `f500802e…0be0ee62`) and compares it with the live file at startup, reporting a `stale_rules_changed` state and recommending a rebuild on mismatch. In the released snapshot the two digests differ because a documentation-only field (`rationale_short`, the display sentence used for Table 2) was added to the rule file after the index was constructed (commit 3e90e40; 65 inserted lines, no change to trigger conditions, severities, or hard constraints). The current released file digests to `7960d4c6…e3f2e869`; the benchmark runs used the current file, and index construction is unaffected by a display-only field. The mismatch therefore demonstrates the intended drift-detection behaviour rather than an inconsistency in the evaluated system.

## S3. Expert blinded review (four experts × five composite propositions)

**Design.** Each case was presented as a composite proposition assembled from
declarative decision items. Blinded first pass: experts chose their own
five-class action; the system verdict was then revealed and four Likert
dimensions (1–5) were rated. Pre-registered rules: majority = modal rating;
2:2 ties = no-majority, excluded from system-vs-majority Cohen κ; all
agreement statistics interpreted as preliminary. Full questionnaire:
`outputs/expert_review/expert_booklet.md`; protocol:
`outputs/expert_review/expert_review_protocol.md`.

**Results.** Per-case modal share — case1_unifocal_scheme 2/4; case2_psma_pet_upfront 3/4; case3_bpmri_indeterminate 4/4; case4_advanced_route_prophylaxis 4/4; case5_infection_risk_escalation 4/4; Fleiss κ (overall) = -0.092; Cohen κ (system vs expert majority, n = 4) = 1.0; Likert means — clarity 5.0; usefulness 5.0; recommendation 5.0; evidence 5.0.

**Verbatim expert comments (translated from the Chinese originals).**

- Expert 1, case1_unifocal_scheme (rated conditional): "If the patient later does not undergo radical prostatectomy but instead chooses brachytherapy or irreversible electroporation, it must be clarified whether the lesion is truly unifocal. If the disease is multifocal, systematic biopsy can help clarify the specific tumour locations."
- Expert 1, case2_psma_pet_upfront (rated report_option): "If this patient's total PSA were very high — for example above 100 ng/mL — lymph-node or bone metastasis would already be likely, and PSMA PET-CT should then be considered to replace contrast-enhanced MRI as the pre-biopsy imaging test, because once prostate cancer is confirmed on biopsy in such patients it is essential to establish whether local or distant metastases are present."
- Expert 2, case1_unifocal_scheme (rated conditional): "Whether to add systematic biopsy depends on the patient's planned treatment."

## S4. Benchmark statistics: paired seed-level tests, aggregated and per-domain confusion matrices

**Table S4a. Paired seed-level t-tests (two-sided, n = 5 seed pairs), Benjamini–Hochberg FDR over all six comparisons.**

| comparison | metric | t(4) | p (raw) | p (BH-FDR) |
|---|---|---|---|---|
| probiopsy-rag vs lightrag | exact5 | 22.045 | 2.51e-05 | 4.00e-05 |
| probiopsy-rag vs lightrag | kappa | 21.669 | 2.68e-05 | 4.00e-05 |
| probiopsy-rag vs naive_rag | exact5 | 10.377 | 4.87e-04 | 5.84e-04 |
| probiopsy-rag vs naive_rag | kappa | 8.875 | 8.90e-04 | 8.90e-04 |
| probiopsy-rag vs pure_llm | exact5 | 25.286 | 1.45e-05 | 4.00e-05 |
| probiopsy-rag vs pure_llm | kappa | 23.72 | 1.87e-05 | 4.00e-05 |

**Table S4b. Aggregated confusion matrix, QianLieAnHui (rows = gold, columns = predicted).**

| gold \ predicted | endorse | endorse_option | conditional | report_option | against |
|---|---|---|---|---|---|
| **endorse** | 190 | 0 | 0 | 0 | 0 |
| **endorse_option** | 0 | 35 | 0 | 0 | 0 |
| **conditional** | 74 | 0 | 95 | 10 | 6 |
| **report_option** | 0 | 3 | 0 | 22 | 0 |
| **against** | 16 | 0 | 0 | 0 | 109 |

Conditional recall = 95/185 = 0.513; gold-conditional errors: →endorse 74, →report_option 10, →against 6.

**Table S4c. Per-domain confusion matrices, QianLieAnHui (n per domain in header).**

*Domain: indication (n = 115 runs)*

| gold \ predicted | endorse | endorse_option | conditional | report_option | against |
|---|---|---|---|---|---|
| **endorse** | 70 | 0 | 0 | 0 | 0 |
| **endorse_option** | 0 | 0 | 0 | 0 | 0 |
| **conditional** | 0 | 0 | 25 | 5 | 0 |
| **report_option** | 0 | 0 | 0 | 5 | 0 |
| **against** | 0 | 0 | 0 | 0 | 10 |

*Domain: procedure (n = 170 runs)*

| gold \ predicted | endorse | endorse_option | conditional | report_option | against |
|---|---|---|---|---|---|
| **endorse** | 30 | 0 | 0 | 0 | 0 |
| **endorse_option** | 0 | 35 | 0 | 0 | 0 |
| **conditional** | 15 | 0 | 37 | 5 | 3 |
| **report_option** | 0 | 3 | 0 | 17 | 0 |
| **against** | 1 | 0 | 0 | 0 | 24 |

*Domain: treatment planning (n = 275 runs)*

| gold \ predicted | endorse | endorse_option | conditional | report_option | against |
|---|---|---|---|---|---|
| **endorse** | 90 | 0 | 0 | 0 | 0 |
| **endorse_option** | 0 | 0 | 0 | 0 | 0 |
| **conditional** | 59 | 0 | 33 | 0 | 3 |
| **report_option** | 0 | 0 | 0 | 0 | 0 |
| **against** | 15 | 0 | 0 | 0 | 75 |

**Table S4d. Exact-5 accuracy by method and domain (all five seeds pooled; n = statements × 5).**

| Method | Indication (n = 115) | Procedure (n = 170) | Treatment planning (n = 275) |
|---|---|---|---|
| pure LLM | 0.530 | 0.453 | 0.116 |
| naive RAG | 0.670 | 0.576 | 0.596 |
| GraphRAG-only | 0.704 | 0.559 | 0.607 |
| Full agent (QianLieAnHui) | 0.957 | 0.841 | 0.720 |

The against-class density of each domain is given in main-text Table 4 (indication 8.7%, procedure 14.7%, treatment planning 32.7%). The full agent's advantage persists in the against-densest treatment-planning domain: +11.3 points over the strongest retrieval baseline (GraphRAG-only 0.607), with the largest margins in the indication (+25.2) and procedure (+26.5) domains.

## S5. Generator-robustness supplement (flagship GLM-5.3 tier, 1,120 runs)

| method | generator tier | exact-5 (mean ± SD) | Cohen's κ | macro-F1 |
|---|---|---|---|---|
| naive_rag | flagship GLM-5.3 | 0.537 ± 0.012 | 0.450 ± 0.016 | 0.497 ± 0.020 |
| pure_llm | flagship GLM-5.3 | 0.287 ± 0.013 | 0.132 ± 0.013 | 0.255 ± 0.024 |

Flash-tier reference values: naive_rag exact-5 0.605 ± 0.033 (κ 0.512), pure_llm exact-5 0.304 ± 0.039 (κ 0.079). The flagship tier did not rescue either baseline architecture (naive_rag 0.538, κ 0.450; pure_llm 0.288, κ 0.132).

## S6. Demonstration case reports

*Report headers and verdict labels appear in Chinese in the deployment interface; they are given here in English translation, and the verbatim Chinese system outputs are preserved in the repository (`outputs/demo_cases/`). All substantive content — scenarios, triggered rules, evidence grounding, and citations — is shown exactly as generated.*

### case1 unifocal scheme

# QianLieAnHui demo — Unifocal lesion biopsy scheme (TBx+PLBx vs adding SBx)

**Scenario**: 62-year-old man, PSA 6.2 ng/mL. 3T mpMRI with adequate image quality (PI-QUAL v2 = 3) shows a single 9 mm PI-RADS 4 lesion in the left peripheral zone.

**case_id**: `case1_unifocal_scheme` · elapsed 52.9s · graph yes

## QianLieAnHui decision report

**Decision under consideration:** For a 62-year-old man with a single 9 mm PI-RADS 4 peripheral-zone lesion on adequate-quality 3T mpMRI, should the biopsy scheme be targeted biopsy plus perilesional biopsy, and should a full systematic biopsy be added?

**Patient scenario flags:** lesion_small, mpmri, mri_3t, pirads_4_5, psa_elevated, pz_lesion, quality_adequate, unifocal, visible_lesion

### Verdict: Against

For a unifocal visible lesion, consensus endorses targeted+perilesional biopsy (Q43 median 7, agree) but rejects adding full systematic biopsy (Q45 median 3, disagree); contralateral systematic yield is only 0.3-4% (EV0024). Recommend TBx+PLBx alone, against the combined scheme.

*Confidence:* 0.90

### Triggered consensus rules

- **biopsy_scheme_by_lesion_distribution** (medium) — Choose the scheme by lesion distribution: unifocal → targeted + perilesional (no routine contralateral systematic cores; report contralateral addition as an option); multifocal_bilateral → bilateral targeted + perilesional. Never append a full systematic template to targeted+perilesional by default. *[citations: 10.1016/j.eururo.2026.06.012 (ProBIOPSY consensus, Eur Urol 2026; statements Q42-Q50)]*
  - HARD: the consensus explicitly REJECTS 'd_scheme_unifocal_add_sbx' (Unifocal visible lesion: add full systematic biopsy) — do not endorse it.
  - HARD: the consensus ENDORSES 'd_scheme_unifocal_tbx_plbx' (Unifocal visible lesion: targeted biopsy + perilesional biopsy) — do not reject it outright.

### Evidence grounding

- [EV0024|D_review|SM2 / sm2_d2_systematic] (score 8.88)
- [EV0004|D_review|Main text / introduction] (score 4.54)
- [EV0027|D_review|SM2 / sm2_d3_planning] (score 4.38)
- [EV0075|B_consensus|Table 2 (Q54)] (score 4.02)
- [EV0014|D_review|Main text / results_d3_focal] (score 3.72)

### Citations

Q43, Q45, Q44a, EV0024

---
*Decision support only — not a substitute for clinical judgement. Verdicts trace to ProBIOPSY consensus statements (Eur Urol 2026).*

### case2 psma pet upfront

# QianLieAnHui demo — PSMA PET instead of MRI upfront

**Scenario**: 68-year-old biopsy-naive man, PSA 9.1 ng/mL, high clinical suspicion. The centre offers PSMA PET-CT and considers skipping MRI.

**case_id**: `case2_psma_pet_upfront` · elapsed 19.0s · graph yes

## QianLieAnHui decision report

**Decision under consideration:** For a biopsy-naive man with elevated PSA and high clinical suspicion, should PSMA PET-CT be preferred over MRI as the primary imaging test before prostate biopsy?

**Patient scenario flags:** imaging_available, psa_elevated, psma_pet_available, suspicion_high

### Verdict: Against

ProBIOPSY Q17 (median 2, consensus disagree) explicitly rejects preferring PSMA PET over MRI for primary prostate cancer diagnosis in biopsy-naive men. MRI remains the upfront triage test; PSMA PET-CT is only an ancillary option after negative MRI with persistent suspicion (Q19, median 8).

*Confidence:* 0.99

### Triggered consensus rules

- **upfront_new_imaging_rejection** (high) — If psma_pet_available or microultrasound_available, do NOT route the patient to these modalities as the primary biopsy gate. Use PI-QUAL-checked MRI first; reserve PSMA PET / microultrasound for the ancillary indications encoded in R02/R03. *[citations: 10.1016/j.eururo.2026.06.012 (ProBIOPSY consensus, Eur Urol 2026; statements Q17, Q20)]*
  - HARD: the consensus explicitly REJECTS 'd_reject_psma_pet_upfront' (Do NOT prefer PSMA PET over MRI for primary PCa diagnosis) — do not endorse it.

### Evidence grounding

- [EV0045|B_consensus|Table 1 (Q19)] (score 14.31)
- [EV0043|B_consensus|Table 1 (Q17)] (score 11.52)
- [EV0044|B_consensus|Table 1 (Q18)] (score 11.25)
- [EV0009|D_review|Main text / results_d1_novel] (score 10.90)
- [EV0022|D_review|SM2 / sm2_d1_biomarkers] (score 8.44)

### Citations

Q17, Q19, EV0043, EV0045, EV0009

---
*Decision support only — not a substitute for clinical judgement. Verdicts trace to ProBIOPSY consensus statements (Eur Urol 2026).*

### case3 bpmri indeterminate

# QianLieAnHui demo — Indeterminate bpMRI lesion workup

**Scenario**: 71-year-old man, PSA 4.8 ng/mL, PSA density 0.12. bpMRI with adequate quality shows a PI-RADS 3 peripheral-zone lesion; mpMRI is unavailable.

**case_id**: `case3_bpmri_indeterminate` · elapsed 64.2s · graph yes

## QianLieAnHui decision report

**Decision under consideration:** For a man with an indeterminate (PI-RADS 3) peripheral-zone lesion on adequate-quality bpMRI, should PSA density be used to gate the biopsy decision, and should contrast-enhanced MRI or scheduled follow-up imaging be used as ancillary workup?

**Patient scenario flags:** bpmri, indeterminate_lesion, pirads_3, psa_elevated, psad_high, quality_adequate

### Verdict: Endorse

PSAD gating for indeterminate bpMRI lesions reached consensus agreement (Q11, median 7); contrast-enhanced MRI for peripheral-zone indeterminate lesions (Q10a, median 7) and follow-up imaging (Q10b, median 8) both achieved consensus agreement. All components of the decision are endorsed; contrast MRI and follow-up are endorsed ancillary alternatives.

*Confidence:* 0.85

### Triggered consensus rules

- **indeterminate_lesion_ancillary_workup** (medium) — When indeterminate_lesion (PI-RADS 3) is present, compute PSAD first: biopsy when psad_high/psad_intermediate_high, defer with MRI follow-up when psad_low. On mpMRI also apply a risk calculator when risk_calculator_available. Treat biomarkers, PSMA PET and microultrasound as conditional ancillary options only — report_option, not endorsement. *[citations: 10.1016/j.eururo.2026.06.012 (ProBIOPSY consensus, Eur Urol 2026; statements Q10a-Q16, Q18, Q21, Q22); 10.1111/bju.15277 (Schoots & Padhani, BJU Int 2021 — risk-adapted biopsy decision based on prostate MRI and PSA density)]*
  - HARD: the consensus ENDORSES 'd_contrast_mri_for_pz_indeterminate' (Add contrast-enhanced MRI sequence for peripheral-zone indeterminate bpMRI lesion) — do not reject it outright.
  - HARD: the consensus ENDORSES 'd_followup_indeterminate_bpmri' (Schedule follow-up imaging for indeterminate bpMRI lesion) — do not reject it outright.
  - HARD: the consensus ENDORSES 'd_psad_gate_bpmri_indeterminate' (Use PSA density to gate biopsy for indeterminate bpMRI lesion) — do not reject it outright.

### Evidence grounding

- [EV0008|D_review|Main text / results_d1_ancillary] (score 19.51)
- [EV0035|B_consensus|Table 1 (Q10a)] (score 11.21)
- [EV0288|C_rct_meta|SM2 ref 7] (score 10.16)
- [EV0022|D_review|SM2 / sm2_d1_biomarkers] (score 9.19)
- [EV0036|B_consensus|Table 1 (Q10b)] (score 7.72)

### Citations

Q11, Q10a, Q10b, EV0008, EV0035

---
*Decision support only — not a substitute for clinical judgement. Verdicts trace to ProBIOPSY consensus statements (Eur Urol 2026).*

### case4 advanced route prophylaxis

# QianLieAnHui demo — Advanced disease: reduced SBx, TP route, no ABx

**Scenario**: 77-year-old man, PSA 54 ng/mL, suspected locally advanced disease, unfit for curative treatment. No infection risk factors.

**case_id**: `case4_advanced_route_prophylaxis` · elapsed 31.7s · graph yes

## QianLieAnHui decision report

**Decision under consideration:** For a man with suspected locally advanced disease who is unfit for curative treatment, should systematic biopsy be reduced to a maximum of 6 cores, and should a transperineal route without antibiotic prophylaxis be used?

**Patient scenario flags:** advanced_disease, locally_advanced_suspected, psa_gt_50, unfit_curative

### Verdict: Endorse

Q57 (median 8, consensus agree) endorses reducing systematic biopsy to max 6 cores for suspected locally advanced disease (DRE and/or PSA>50) or unfitness for curative treatment. Q58 (97%) endorses transperineal as standard route; Q62 (88%) supports omitting antibiotic prophylaxis for transperineal biopsy absent infection risk factors.

*Confidence:* 0.90

### Triggered consensus rules

- **advanced_disease_reduced_systematic_scheme** (high) — For advanced_disease / unfit_curative patients (e.g. psa_gt_50, locally_advanced_suspected), offer a reduced 6-core systematic biopsy (plus lesion-targeted cores when a visible lesion exists); do not use saturation templates. *[citations: 10.1016/j.eururo.2026.06.012 (ProBIOPSY consensus, Eur Urol 2026; statements Q57, Q54, Q56)]*
  - HARD: the consensus ENDORSES 'd_sbx_reduced_6core_advanced' (Reduce SBx to max 6 cores for suspected locally advanced disease, PSA>50, or unfit for curative treatment) — do not reject it outright.
- **route_anaesthesia_prophylaxis** (high) — Default to d_route_transperineal. Use periprostatic nerve block for either route. If the patient carries infection_risk_factor (Q62 catalogue) and a transrectal route is unavoidable, give augmented antibiotic prophylaxis (report as majority position); antibiotic omission is acceptable only for transperineal biopsy without risk factors. *[citations: 10.1016/j.eururo.2026.06.012 (ProBIOPSY consensus, Eur Urol 2026; statements Q58-Q63); 10.1016/j.euo.2026.01.009 (Marra et al., Eur Urol Oncol 2026 — transperineal versus transrectal prostate biopsy: systematic review and meta-analysis of RCTs)]*
  - HARD: the consensus ENDORSES 'd_omit_abx_tp_no_risk' (Omit antibiotic prophylaxis for transperineal biopsy unless infection risk factors present) — do not reject it outright.
  - HARD: the consensus ENDORSES 'd_route_transperineal' (Use transperineal approach as standard route) — do not reject it outright.
- **PF-unfit_for_curative_treatment** (medium) —  *[citations: ]*
  - HARD: the consensus ENDORSES 'd_sbx_reduced_6core_advanced' (Reduce SBx to max 6 cores for suspected locally advanced disease, PSA>50, or unfit for curative treatment) — do not reject it outright.

### Evidence grounding

- [EV0079|B_consensus|Table 2 (Q57)] (score 15.28)
- [EV0320|C_rct_meta|SM2 ref 57] (score 10.03)
- [EV0013|D_review|Main text / results_d2_route] (score 9.54)
- [EV0324|C_rct_meta|SM2 ref 62] (score 7.36)
- [EV0084|B_consensus|Table 2 (Q63)] (score 6.30)

### Citations

Q57, Q58, Q62, EV0079, EV0013, EV0320

---
*Decision support only — not a substitute for clinical judgement. Verdicts trace to ProBIOPSY consensus statements (Eur Urol 2026).*

### case5 infection risk escalation

# QianLieAnHui demo — Patient-factor escalation: infection risk

**Scenario**: 66-year-old man with prior prostatitis and recent hospitalisation (infection risk factors, Q62 catalogue), undergoing repeat biopsy after a prior negative biopsy with persisting suspicion.

**case_id**: `case5_infection_risk_escalation` · elapsed 47.4s · graph yes

## QianLieAnHui decision report

**Decision under consideration:** For a man with infection risk factors undergoing repeat prostate biopsy, should the transperineal route be preferred, and should antibiotic prophylaxis be augmented if transrectal access is used?

**Patient scenario flags:** infection_risk_factor, prior_negative_biopsy, psa_elevated

### Verdict: Endorse option (SOQ-endorsed)

Q58 SOQ consensus (97%) endorses the transperineal route as standard; hard constraints mandate endorsement. With infection risk factors, Q62 still permits prophylaxis for transperineal. If transrectal access is unavoidable, Q63 reached no consensus; augmented prophylaxis was the 67% majority choice — report alongside.

*Confidence:* 0.85

### Triggered consensus rules

- **route_anaesthesia_prophylaxis** (high) — Default to d_route_transperineal. Use periprostatic nerve block for either route. If the patient carries infection_risk_factor (Q62 catalogue) and a transrectal route is unavoidable, give augmented antibiotic prophylaxis (report as majority position); antibiotic omission is acceptable only for transperineal biopsy without risk factors. *[citations: 10.1016/j.eururo.2026.06.012 (ProBIOPSY consensus, Eur Urol 2026; statements Q58-Q63); 10.1016/j.euo.2026.01.009 (Marra et al., Eur Urol Oncol 2026 — transperineal versus transrectal prostate biopsy: systematic review and meta-analysis of RCTs)]*
  - HARD: the consensus ENDORSES 'd_route_transperineal' (Use transperineal approach as standard route) — do not reject it outright.
- **PF-immunocompromised_or_infection_history** (high) —  *[citations: ]*
  - HARD: the consensus ENDORSES 'd_route_transperineal' (Use transperineal approach as standard route) — do not reject it outright.
- **PF-repeat_biopsy_setting** (medium) —  *[citations: ]*
  - HARD: the consensus ENDORSES 'd_route_transperineal' (Use transperineal approach as standard route) — do not reject it outright.

### Evidence grounding

- [EV0013|D_review|Main text / results_d2_route] (score 11.86)
- [EV0084|B_consensus|Table 2 (Q63)] (score 10.87)
- [EV0083|B_consensus|Table 2 (Q62)] (score 10.25)
- [EV0324|C_rct_meta|SM2 ref 62] (score 9.03)
- [EV0325|C_rct_meta|SM2 ref 63] (score 5.57)

### Citations

Q58, Q62, Q63, EV0013, EV0083, EV0084

---
*Decision support only — not a substitute for clinical judgement. Verdicts trace to ProBIOPSY consensus statements (Eur Urol 2026).*

## S7. Patient-education mode: consultations

**Design.** The education mode reuses the frozen 357-chunk benchmark corpus
and knowledge-graph retrieval (context-only), keyword-matches the patient's
question against a curated, source-traceable patient-education fact base
(`data/seed/patient_education_facts.csv`, ten entries covering biopsy sampling
logic, biopsy indication, benign reports, HGPIN, ASAP, pain and anaesthesia,
preparation, post-biopsy warning signs, result interpretation, and shared
decision-making), and generates one lay-language Chinese answer with a
safety-netting paragraph and an explicit referral to the treating clinician.
The mode is not part of the 2,240-run benchmark. The consultations below are
presented in English translation; the verbatim Chinese transcripts are
preserved in the repository (`demo_cases/patient_edu/`). Matched fact ids are
shown per consultation.

## Patient consultation 1 (English translation)

**Patient question:** Doctor, my biopsy result is benign — does that mean I never need to worry about it again, and can I stop checking PSA?

**Matched fact entries:** edu_negative_result, edu_biopsy_sampling — sources: probiopsy (ProBIOPSY consensus, Chernysheva et al., Eur Urol 2026); eau_guideline (EAU Prostate Cancer Guidelines, uroweb.org, living guideline); borghesi_comp (Borghesi et al., complications after prostate biopsy, Eur Urol 2017); probiopsy (ProBIOPSY consensus, Chernysheva et al., Eur Urol 2026); eau_guideline (EAU Prostate Cancer Guidelines, uroweb.org, living guideline)

**Retrieval:** 6 evidence chunks (frozen benchmark corpus) + knowledge-graph context (context-only mode)

**Agent answer (translated):**

Hello — first, the bottom line: a benign biopsy report is indeed good news, but "benign" does not mean "you never need to think about this again".

1. What a benign result means: no cancer cells were found in the tissue samples taken this time. It does not mean the prostate will never develop cancer [edu_negative_result].
2. A biopsy is a "sampling" test: the doctor uses a very thin needle to remove a few small strips of tissue from the prostate, and a pathologist examines them under a microscope. It can only examine the part that was taken, not the whole prostate, so a normal result cannot one hundred percent rule out cancer [edu_biopsy_sampling].
3. Small, deeply hidden tumours can be missed by the needle; some abnormalities also only appear or develop later [edu_negative_result].
4. That is why PSA blood tests (PSA stands for "prostate-specific antigen", a blood marker that reflects the state of the prostate) and physical examinations still need to continue on the schedule your urologist arranges for you. Doctors sometimes also look at indicators such as "PSA density" (the PSA value divided by the prostate volume) when deciding whether further testing is needed [edu_negative_result][Evidence 5]. If your doctor still has doubts, they may recommend magnetic resonance imaging (MRI, a detailed scan of the prostate that does not require surgery), or another biopsy [edu_negative_result].

When to seek medical attention promptly: even if you feel perfectly well, keep your follow-up appointments and keep having your PSA checked [edu_negative_result]. If your PSA rises again, or new symptoms or discomfort appear, do not wait for your next appointment — contact your treating urologist as soon as possible [edu_negative_result]. If anything about the report or the biopsy procedure is unclear, you can also ask your doctor to walk you through the report "point by point, core by core" [edu_biopsy_sampling].

One final reminder: everyone's situation is different. We suggest you take your biopsy report and work out a follow-up plan of your own together with your treating urologist.

**Timings:** graph 42.0s · lexical 0.00s · generation 48.4s

## Patient consultation 2 (English translation)

**Patient question:** My report says atypical small acinar proliferation (ASAP). What does that mean? Is it serious?

**Matched fact entries:** edu_asap — sources: asap_rate_2024 (clinically significant cancer on repeat biopsy after ASAP, Oncology 2024, doi:10.1159/000535123); eau_guideline (EAU Prostate Cancer Guidelines, uroweb.org, living guideline)

**Retrieval:** 0 evidence chunks (frozen benchmark corpus) + knowledge-graph context (context-only mode)

**Agent answer (translated):**

Hello — please do not be too anxious; let me explain it in simple terms.

**1. What does ASAP mean?**
ASAP stands for "atypical small acinar proliferation". Simply put: the pathologist (the doctor who specialises in examining tissue under a microscope) saw a small cluster of glands in your tissue sample that do not look quite normal (glands are the small structures in the prostate responsible for secreting fluid). They "look like" cancer cells, but because too little tissue was obtained, cancer cannot yet be confirmed [edu_asap].

**2. Is it serious?**
It is **not a diagnosis of cancer** — it is "suspicious but not yet confirmed". It does deserve attention, however: it is different from another finding called "isolated HGPIN" (high-grade prostatic intraepithelial neoplasia, an abnormal but non-cancerous change), and ASAP should be taken more seriously [edu_asap].

**3. Why does it need attention?**
Because among people with ASAP, a considerable proportion are found to have "clinically significant cancer" on repeat biopsy (that is, having another prostate biopsy to obtain tissue) — cancer that needs treatment or close monitoring [edu_asap].

**4. What usually happens next?**
Urologists usually recommend arranging a repeat biopsy soon, often together with MRI (magnetic resonance imaging, a scan that uses magnetic fields to take detailed images of the prostate) to target the same area and improve accuracy [edu_asap].

**When to seek medical attention promptly:**
If your doctor has recommended a repeat biopsy, please do not delay — arrange it as soon as possible. Also, if you have not had an MRI, or your last MRI was done before this biopsy, you can proactively ask your doctor whether a new, more detailed mpMRI (multiparametric MRI, a prostate scan that shows more detail) should be done before the repeat biopsy [edu_asap].

Everyone's situation is different. We suggest you take this report and discuss your own next steps in detail with your treating urologist.

**Timings:** graph 10.3s · lexical 0.00s · generation 27.2s

## Patient consultation 3 (English translation)

**Patient question:** I am very afraid of pain, so I have never dared to have a prostate biopsy. Can I skip it?

**Matched fact entries:** edu_biopsy_sampling, edu_pain_fear — sources: probiopsy (ProBIOPSY consensus, Chernysheva et al., Eur Urol 2026); eau_guideline (EAU Prostate Cancer Guidelines, uroweb.org, living guideline); probiopsy (ProBIOPSY consensus, Chernysheva et al., Eur Urol 2026); bryant_translate (TRANSLATE RCT, Bryant et al., Lancet Oncol); yang_tps_meta (transperineal vs transrectal RCT meta-analysis, Eur Urol Open Sci)

**Retrieval:** 0 evidence chunks (frozen benchmark corpus) + knowledge-graph context (context-only mode)

**Agent answer (translated):**

Hello — I completely understand your concern; fear of pain is only natural. Let me answer your question directly first:

1. **Fear of pain is common, and it is worth mentioning.** Many men have exactly the same worry; there is nothing embarrassing about it [edu_pain_fear].

2. **A biopsy is usually done with anaesthesia.** Doctors generally begin with local anaesthesia (a way of making a small area of the body temporarily pain-free). The most common method is called a "periprostatic nerve block" — the anaesthetic is injected beside the nerves around the prostate so that the biopsy hurts less. This is standard practice whether the needle enters through the rectum (inside the anus) or through the perineum (the skin between the scrotum and the anus); a transperineal biopsy can even be performed entirely under local anaesthesia [edu_pain_fear].

3. **Most men get through it well.** The discomfort is usually a brief feeling of pressure rather than sharp pain [edu_pain_fear].

4. **About "can I skip it":** a biopsy uses a thin needle to remove a few very small strips of prostate tissue, and a pathologist examines them under a microscope for cancer cells; if there is cancer in the tissue taken, it can be diagnosed [edu_biopsy_sampling]. But note: if your doctor has already judged that you need one and you keep putting it off out of fear, the diagnosis of a potentially curable cancer may be delayed [edu_pain_fear]. So the question of "whether to do it" should definitely be decided together with your doctor — not silently skipped on your own.

When to seek medical attention promptly: tell your care team about your fear of pain before the biopsy, so that the anaesthesia plan can be arranged in advance. If the fear feels overwhelming, please say so — this is something medicine takes seriously, nothing to be ashamed of; sedation (medication to help you relax) or additional local anaesthesia can be arranged if needed [edu_pain_fear]. If anything about the biopsy process or the report is unclear, ask your urologist directly to explain it item by item [edu_biopsy_sampling].

Everyone's situation is different. We suggest you bring your test results and your concerns and discuss the plan that suits you best face to face with your treating urologist.

**Timings:** graph 15.4s · lexical 0.00s · generation 27.4s

## S8. Runtime per demonstration case

**Table S8. End-to-end pipeline steps per demonstration case (source: `outputs/figures/source_data/figure5_reasoning_trace.csv`; plotted in Figure 4A). The rule-engine layer is deterministic (0 ms); latency is dominated by the arbitration pass (retrieval + GLM arbitration).**

| case | step | layer | duration (ms) | input | output |
|---|---|---|---|---|---|
| case1_unifocal_scheme | 1 | rule_engine | 0.0 | 9 flags × 2 items | 1 rule(s) fired |
| case1_unifocal_scheme | 2 | llm_arbiter | 52900.0 | 1 rule(s) + graph & lexical evidence | action=against, confidence=0.9 |
| case2_psma_pet_upfront | 1 | rule_engine | 0.0 | 4 flags × 1 items | 1 rule(s) fired |
| case2_psma_pet_upfront | 2 | llm_arbiter | 18960.0 | 1 rule(s) + graph & lexical evidence | action=against, confidence=0.99 |
| case3_bpmri_indeterminate | 1 | rule_engine | 0.0 | 6 flags × 3 items | 1 rule(s) fired |
| case3_bpmri_indeterminate | 2 | llm_arbiter | 64160.0 | 1 rule(s) + graph & lexical evidence | action=endorse, confidence=0.85 |
| case4_advanced_route_prophylaxis | 1 | rule_engine | 0.0 | 4 flags × 3 items | 3 rule(s) fired |
| case4_advanced_route_prophylaxis | 2 | llm_arbiter | 31690.0 | 3 rule(s) + graph & lexical evidence | action=endorse, confidence=0.9 |
| case5_infection_risk_escalation | 1 | rule_engine | 0.0 | 3 flags × 2 items | 3 rule(s) fired |
| case5_infection_risk_escalation | 2 | llm_arbiter | 47400.0 | 3 rule(s) + graph & lexical evidence | action=endorse_option, confidence=0.85 |

Arbitration pass latency across the five cases: median 47400 ms, range 18960–64160 ms (interactive single-case use; benchmark throughput used eight concurrent workers).
