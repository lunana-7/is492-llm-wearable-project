# Released Track B protocol

## Question and units

Evaluate first-confirmation behavior over generated normalized embeddings. The unit is an episode, not a person, image, or independent frame. Each episode has twelve observations and at most one identity decision. No human participants or biometric images are part of this study.

## Fixed dataset

Four seeds (49201–49204), 40 generated identities per seed, 128 dimensions, three enrollment templates per identity. Each seed supplies 25 episodes in each of eight conditions. Total: 800 episodes, 9,600 frames, 500 known episodes, 300 unknown episodes. Per-condition n=100. The JSON manifest and `generate.py` define every distribution and hash.

| Condition | Ground truth | Construction | Question |
|---|---|---|---|
| clean_known | Enrolled identity | Cosine target centered .84 | Can stable strong evidence confirm? |
| borderline_known | Enrolled identity | Cosine target centered .62 | How does a threshold affect marginal evidence? |
| weak_known | Enrolled identity | Cosine target centered .51 | How often does the policy abstain on weak evidence? |
| interrupted_known | Enrolled identity | Only frames 0 and 2 usable | Can stale partial evidence cross an invalid frame? |
| identity_switch_known | Enrolled identity | First two frames favor the wrong identity | Can premature commitment hide later correction? |
| random_unknown | Unknown | Random unit vectors | Does the policy reject dissimilar outsiders? |
| transient_impostor | Unknown | First frame strong, later frames weak | Does confirmation suppress a one-frame confuser? |
| persistent_impostor | Unknown | Persistent cosine target centered .66 | Can consistently wrong evidence defeat agreement? |

Cosine target refers to the generated identity center. The actual maximum enrollment-template score can differ because enrollment templates also contain noise. Clipping and normal standard deviations are specified in the generator. The generator deliberately controls the failure modes; results do not estimate a camera distribution.

## Procedures

1. Use released NPZ arrays and JSON labels. Regenerate only as a separate provenance check.
2. Normalize the templates and queries during generation. Match by maximum dot product over all templates for each identity.
3. Apply all eight policy variants to identical episodes. Record the first confirmed identity and frame, or -1 for abstention.
4. Compute precision, enrolled recall, identification F1, wrong-known decisions, unknown false acceptance, and overall episode correctness. Preserve denominators.
5. Bootstrap whole episodes, 1,000 resamples with seed 119. Interpret intervals as conditional on generated rosters and the synthetic workload.
6. Measure CPU lookup separately: 30 warm-ups and 200 runs at each roster size, with generation and model inference excluded.
7. Inspect condition-level errors and the interrupted-frame counterexample. Report zero margin effect when observed, rather than dropping that ablation.

No parameter is selected as a calibrated deployment threshold. No real-image train/test split is claimed. The threshold sweep is exploratory and all tested operating points remain visible.

## Architecture and evaluated boundary

```mermaid
flowchart LR
    A[Glasses video] --> B[Phone frame copy]
    B --> C[ML Kit face detection]
    C --> D[Crop and TFLite embedding]
    D --> E[Maximum cosine roster match]
    E --> F[Consecutive match policy]
    F --> G[DAT lens card]
    H[Released synthetic vectors] --> E
```

Only E and F are benchmarked here, plus the host implementation's CPU lookup timing. A–D and G require separate device/model evidence. The browser replay demonstrates E/F outcomes with precomputed identity scores from the released fixtures.

## Failure categorization

Classify outcomes as correct identification, missed known, wrong known, correctly rejected unknown, or accepted unknown. Independently inspect whether a confirmation violates the intended uninterrupted-valid-frame contract. A correct identity label can still use invalidly retained evidence. Qualitative findings refer to engineering traces, not participant interviews.
