# Name Check: Evaluating Matching and Confirmation in a Consent-Oriented Wearable Recognition Prototype

**Authors:** Min Kim, Aman Bhaumik Joshi, Steven Wang, and Neha Manishankar

**Course:** IS 492, Generative AI & Human-AI Systems, University of Illinois Urbana-Champaign

**Date:** December 3, 2026

**Evaluation track:** B, algorithmic evaluation of matching and first-confirmation policy

**Public interactive demo:** https://namecheck-mink4-cp4.minkxyz.chatgpt.site

**Repository baseline:** `a9e6d2c`, before the Checkpoint 4 evaluation additions


## Abstract

Name Check is the latest wearable prototype in the ContextLens project. It associates an enrolled face with a local profile and sends a short identity card to Meta Ray-Ban Display glasses. This report evaluates the matching and confirmation policy rather than claiming unmeasured camera accuracy or user benefit. We release 800 synthetic vector episodes spanning eight conditions, compare eight policy variants, measure CPU lookup time, and inspect failure cases. A source-level counterexample shows that unusable frames can preserve an earlier candidate, violating the intended consecutive-frame rule. Resetting that state removes interrupted confirmations, while changing the rejection trade-off. Persistent confusers still defeat both two-frame variants in 100 of 300 unknown episodes. Three-frame confirmation reduces early wrong-identity decisions in the constructed switching condition. These findings support a specific state-reset patch and a public browser replay. They do not establish biometric accuracy, demographic fairness, or physical camera-to-lens latency. The contribution is an auditable evaluation package with explicit evidence boundaries.

## 1. Introduction

Recognizing someone without remembering their name creates friction in classrooms, conferences, and service interactions. Looking up a profile on a phone can interrupt the conversation. ContextLens originally proposed combining recognition, approved contextual information, and generative assistance in a wearable interface. The current Name Check prototype narrows the visible interaction: an operator enrolls a profile, starts recognition from the phone, and receives a name, description, and optional thumbnail on a glasses display. The intended setting is a small, explicitly enrolled group, rather than identification of unknown bystanders.

That workflow makes recognition errors consequential. A missed match withholds a reminder, while a false match can attach another person's information to someone in view. An identity card can also appear more authoritative than its underlying similarity score warrants. Therefore, speed alone is insufficient. The system needs an explicit rule for turning uncertain frame-level evidence into a displayed identity, and the evaluation needs to distinguish successful software behavior from claims about people, hardware, or social usefulness.

The repository contains several stages of development. Checkpoint 1 frames the contextual-memory problem and literature corpus. Checkpoint 2 explores the prototype and interaction design. Checkpoint 3 includes Android recognition work and a separate consent-and-review speech module. The latest Checkpoint 4 upload contains updated Kotlin source files and an app README, but the final-report and deployment-link files were empty at the start of this work. No Checkpoint 4 participant dataset or recorded device trial table was available. Historical test records therefore serve as engineering context, not as newly collected capstone results.

We chose Track B and evaluated a bounded algorithmic question that can be reproduced with the available artifacts: how do cosine thresholds and confirmation rules behave when known, unknown, interrupted, and misleading signals arrive? The benchmark uses generated normalized vectors and known labels. It does not run face detection or a neural embedding model. This scope allows direct inspection of decision logic without collecting biometric data, but restricts the conclusions to the specified policy and fixture distribution.

The work contributes a released fixture set, eight policy ablations, episode-level outputs, uncertainty estimates, CPU lookup measurements, and a failure taxonomy. It also identifies and patches a mismatch between the stated consecutive-frame rule and two invalid-frame code paths. Finally, it provides a working public replay that lets viewers inspect both correct and unsafe decisions. The principal engineering result is specific: clearing stale candidate state enforces the intended confirmation contract, but repeated similarity evidence alone does not solve identity uncertainty.

## 2. Related Work

The project began with the Checkpoint 1 literature corpus, which connects wearable interfaces, contextual assistance, and human interaction. Three papers from that corpus are especially relevant to the final system and evaluation. We use them to motivate design questions, while keeping their reported capabilities separate from our own evidence.

VisionClaw couples egocentric perception on smart glasses with agentic task execution, including actions initiated during everyday activity (Liu et al., 2026). Its distinction between perception and downstream action is important here: detecting a plausible visual signal does not automatically justify displaying identity information. Name Check implements a much narrower interaction than the broader agent system. Our replay isolates the decision boundary between a matched representation and the first identity card. We do not reproduce VisionClaw's studies, tasks, or reported interaction benefits.

ProAgent investigates proactive assistance using on-demand sensory context and tiered perception (Yang et al., 2026). That design raises a useful question for a wearable prototype: when should the system spend additional effort or take an action, and when should it wait? In Name Check, a confirmation streak is a simple temporal gate before display. The benchmark tests that gate directly. It does not evaluate proactive reasoning, tool execution, or the sensing-efficiency improvements studied by ProAgent. The connection is architectural rather than an assertion of equivalent performance.

GazeMind represents eye-tracking information for LLM reasoning about cognitive load and personalized assistance (Wang et al., 2026). It illustrates that wearable behavior must be interpreted against task and user context. Name Check does not measure gaze, cognitive load, or personalization outcomes. Instead, the paper motivates a limitation of our current metrics: a correctly matched synthetic identity is not evidence that a reminder was useful, unobtrusive, or trusted. Those questions require separate observations of people using the device.

FaceNet provides foundational background for compact face representations and similarity-based verification (Schroff et al., 2015). The Android source loads a TensorFlow Lite embedding model, standardizes image values, normalizes its output, and compares stored templates through a dot product. For unit vectors, that dot product equals cosine similarity. However, citing FaceNet does not identify the historical binary in this repository or establish its training data, licensing, accuracy, or preprocessing compatibility. Accordingly, the benchmark begins after embedding generation and uses generated vectors rather than presenting itself as a FaceNet replication.

These sources suggest a common evaluation discipline: separate the components of a wearable pipeline and collect evidence appropriate to each claim. Our policy study can reveal state errors, threshold sensitivity, and constructed confuser failures. It cannot inherit recognition accuracy from a model paper or interaction benefits from another system's user study. That distinction guided the final report, public demo, and artifact documentation.

## 3. Methodology and System Architecture

### 3.1 Wearable prototype and decision path

The current source describes an Android app based on Meta's CameraAccess sample. The glasses provide a video stream; the phone copies a frame through PixelCopy, performs ML Kit face detection, selects the largest face, crops it, computes an embedding, and compares that embedding with stored roster templates. The matcher chooses the highest score across all templates and accepts the associated profile if the score reaches the threshold. The default threshold is 0.60, and the recognizer requests two matching frames before the first display decision.

The source configures a 512-pixel-wide frame copy and a 100 ms pause between loop iterations. These are implementation settings, not observed throughput. Detection, inference, scheduling, and device transport also consume time. After confirmation, the app sends a profile card through the DAT display interface and uses an eight-second display interval. The benchmark evaluates the first confirmation only. It excludes card-hold behavior, dismissal, later re-identification, stream lifecycle, and failures in transmitting content to the lens.

The source stores names, descriptions, templates, and optional thumbnails locally through an AES-GCM helper backed by Android Keystore. This is a useful storage control, but it does not by itself establish informed consent, access governance, or secure handling at every boundary. The current roster loader also includes a plaintext fallback after a decryption exception, which requires further review. We therefore describe the prototype as consent-oriented rather than claiming that every consent and privacy control has been completed.

### 3.2 Reference implementation and targeted patch

We implemented a portable reference in `evaluation/policy.py`. It reproduces maximum-template identity scoring, inclusive threshold comparison, identity-specific streak accumulation, and the first-confirmation decision. The source variant preserves a candidate across invalid frames, matching the two relevant branches in baseline `a9e6d2c`. The strict variant clears candidate and streak whenever a frame is unusable. Neither implementation is a replacement for the entire Android recognizer.

A counterexample has three observations: a valid match for one identity, an unusable frame, and another valid match for the same identity. The source can confirm at the third observation even though the supporting frames are not consecutive. We added resets after failed frame copies and unusable crops in `LiveRecognizer.kt`; the crop path also clears displayed content. Twelve portable tests check normalization, threshold boundaries, template aggregation, switches, abstention, margin rejection, and the interrupted-frame counterexample. They pass, but they do not establish compiled Kotlin parity or verify physical display behavior.

### 3.3 Generative AI and prompt boundaries

The earlier ContextLens design included generative contextual reminders. The existing Checkpoint 3 speech module uses Whisper transcription and a Qwen-backed quote-selection workflow, followed by explicit review and approval. Its prompt, output schema, and tests remain available in the historical folder. That module is separate from the current identity-card recognition loop and is not invoked in this benchmark or public demo. We report no new model-comparison, token-quality, or speech-integration result for it.

This distinction matters because the final prototype currently retrieves a stored description rather than generating one during recognition. There are no experimental prompt variants in the matching study. The ablations vary the matching and temporal policy instead. The appendix links the historical prompt artifacts so readers can inspect the project's generative component without mistaking it for an evaluated part of the current glasses pipeline.

### 3.4 Artifact and browser architecture

The browser application is a static interactive replay. It loads eight representative recorded episodes and the measured benchmark summary, then executes the same threshold and streak rules in JavaScript. It asks viewers to acknowledge the synthetic scope before playback. It requests no camera or microphone access, stores no real profiles, and makes no model calls. The replay exposes frame scores, candidate state, streak count, and outcomes, including false acceptance.

For Android reproducibility, an assembly script combines the latest Checkpoint 4 Kotlin files with tracked build scaffolding from Checkpoint 3. It creates a separate source project without copying private credentials or automatically redistributing model weights of uncertain provenance. Source assembly succeeded. Android compilation and physical testing were not performed in the current environment, which has no configured JDK or attached glasses.

## 4. Evaluation Design

### 4.1 Questions and scope

The study asks four questions. First, does the implementation enforce consecutive valid evidence? Second, how do one-, two-, and three-frame gates change recognition, rejection, and early wrong-identity decisions? Third, how sensitive are results to thresholds and a top-two score margin? Fourth, how does CPU lookup time change with roster size? These are algorithmic questions about a released workload, rather than hypotheses about the prevalence of real camera conditions.

### 4.2 Dataset construction and access

The release contains four seeded fixture files, using seeds 49201 through 49204. Each seed creates 40 normalized 128-dimensional identity centers and three enrollment templates per identity. Templates add independent Gaussian perturbations with standard deviation 0.015 before normalization. Query vectors combine a center with a random orthogonal direction at a specified target cosine. This construction controls difficulty explicitly; it does not estimate a learned model's similarity distribution.

Each seed contributes 25 episodes in each of eight conditions. The complete dataset therefore contains 800 episodes, 9,600 frames, 500 known episodes, and 300 unknown episodes. Every episode contains twelve observations. Five conditions have enrolled ground truth: clean, borderline, weak, interrupted, and identity-switching. Three have unknown ground truth: random unknowns, a single strong confuser, and a persistent strong confuser. Each condition contains 100 episodes across the four seeds.

Clean query cosine targets center near 0.84, borderline targets near 0.62, and weak targets near 0.51. Persistent unknown confusers center near 0.66 despite having an unknown label. The transient condition places one strong confuser at the first frame and weak signals afterward. Identity-switch episodes begin with two strong frames pointing to a different enrolled profile, followed by the intended profile. Interrupted episodes permit usable observations only at indices zero and two. That last condition models invalid-copy or rejected-crop paths, not a successful no-face detection, which already resets state in the baseline source.

The manifest, generator, arrays, labels, and content hashes are released under `docs/study_materials/fixtures`. Regeneration uses the recorded seeds and dependency versions. Logical array hashes distinguish dataset content from NPZ container timestamps. No participant recruitment, face photographs, personal identities, or demographic attributes were used. The dataset is standardized for this project and released for repeatable comparison; it is not an established public face-recognition benchmark.

### 4.3 Baselines and ablations

All eight variants receive the same fixtures. The historical source uses threshold 0.60 and a two-frame streak with invalid-frame retention. The patched reference uses the same settings with strict invalid-frame reset. Additional variants use one frame, three frames, thresholds 0.50, 0.70, or 0.80, and a 0.08 top-two identity-score margin. Threshold sweeps retain the strict two-frame rule, isolating that setting within the comparison.

These values are exploratory design settings. We did not tune a deployed threshold on a held-out real-image calibration set or select a universally optimal operating point. The reference's score aggregation is held constant across variants. The experiment consequently attributes differences to the defined policy changes within this generated workload, while leaving detector quality, embedding training, enrollment quality, and display reliability outside the comparison.

### 4.4 Metrics and analysis

Each episode produces at most one identity decision. A correct enrolled prediction counts as a true positive. A wrong enrolled prediction or acceptance of an unknown counts as a false positive; a missed correct enrolled identification contributes to false negatives. Precision is correct enrolled predictions divided by all accepted predictions. Recall is correct enrolled predictions divided by 500 known episodes. Identification F1 is their harmonic mean. Unknown false acceptance uses its own denominator of 300 unknown episodes.

Overall correctness additionally rewards abstention on unknown episodes. We report it separately because its meaning changes with the chosen known/unknown mix. Frame-level observations are not treated as independent samples. Percentile intervals use 1,000 bootstrap resamples of whole episodes, with a fixed resampling seed. They quantify variability under the released synthetic workload, conditional on its generated rosters; repeated use of those rosters and only four generation seeds limit broader inference.

Decision time is the first-confirmation frame index multiplied by an assumed 100 ms interval. It is a simulated policy delay from the first observed frame, not a device measurement. Medians include only correctly identified known episodes, so they compare changing subsets. Separately, CPU lookup timing uses 30 warm-ups and 200 measured single-query runs at each roster size. The timing excludes dataset generation, embedding inference, camera transport, and lens updates. The environment and raw episode outcomes are preserved with the results.

## 5. Results and Discussion

### 5.1 Overall policy comparison

Table 1 summarizes the recorded outcomes. Counts are included to make denominators and trade-offs visible. The labels “source” and “strict” identify candidate-retention behavior rather than different face models.

| Variant | Correct known / 500 | Wrong known / 500 | Accepted unknown / 300 | Precision | Recall | Identification F1 |
|---|---:|---:|---:|---:|---:|---:|
| Source, 0.60, two frames | 302 | 100 | 100 | 60.2% | 60.4% | 60.3% |
| Strict, 0.60, two frames | 202 | 100 | 100 | 50.2% | 40.4% | 44.8% |
| Strict, 0.60, one frame | 353 | 100 | 200 | 54.1% | 70.6% | 61.2% |
| Strict, 0.60, three frames | 284 | 0 | 100 | 74.0% | 56.8% | 64.3% |
| Strict, 0.50, two frames | 299 | 100 | 100 | 59.9% | 59.8% | 59.9% |
| Strict, 0.70, two frames | 106 | 100 | 15 | 48.0% | 21.2% | 29.4% |
| Strict, 0.80, two frames | 146 | 54 | 0 | 73.0% | 29.2% | 41.7% |
| Strict, 0.60, two frames, margin 0.08 | 202 | 100 | 100 | 50.2% | 40.4% | 44.8% |

![Identification F1 and bootstrap intervals](figures/ablation_f1.png)

The source F1 interval is approximately 56.3–64.1%, compared with 40.4–49.2% for strict two-frame confirmation and 60.6–68.2% for strict three-frame confirmation. These intervals are descriptive for this constructed mix. They do not imply a confidence interval for accuracy on students, conference attendees, or another face dataset.

### 5.2 Fixing a contract violation can lower apparent recall

All 100 interrupted episodes confirm under the source policy, while strict two-frame confirmation abstains on all 100. The source can reuse the first valid match after an intervening unusable frame. The strict policy enforces the stated consecutiveness requirement and therefore loses those nominally correct labels. This explains the exact 100-episode reduction from 302 to 202 correct known decisions.

The result is a warning about optimizing the headline metric without inspecting its definition. A ground-truth identity can be correct even when the evidence used to display it violates the intended safety contract. We retain the stricter reset because it makes the implementation consistent with that contract, while reporting the recall cost openly. The synthetic interruption condition demonstrates the logic error and patch; it does not estimate how often physical camera failures occur.

### 5.3 Persistence and early wrong identities

One-frame confirmation accepts 200 unknown episodes. Two-frame confirmation reduces that to 100 by blocking the deliberately transient confusers, but every persistent-confuser episode remains accepted. Repeating a systematically misleading signal provides agreement without independent identity evidence. The unknown false-accept rate is therefore 33.3% for both two-frame variants under the chosen unknown mix.

The three-frame variant eliminates the 100 early wrong-known decisions observed with the two-frame variants. In the switching fixtures, the misleading identity lasts exactly two frames, so a three-frame gate waits long enough for the intended identity to stabilize. This favorable result follows directly from the constructed failure duration. A longer misleading run could defeat it. Consequently, the experiment supports testing temporal policies against multiple error durations rather than declaring three frames generally safe.

### 5.4 Threshold and margin sensitivity

Raising the strict two-frame threshold from 0.60 to 0.70 reduces accepted unknowns from 100 to 15, but correct known decisions fall from 202 to 106. At 0.80, no unknown episode is accepted, while 146 known episodes receive the correct identity and 54 receive the wrong identity. Zero observed unknown acceptance on these 300 fixtures is not proof of a zero population error rate.

![Threshold sensitivity](figures/threshold_tradeoff.png)

Correct-known recall is not monotonic across every threshold. A higher threshold can reject an early wrong candidate, allowing a later correct identity to become the first confirmed decision. That competing-outcome effect helps explain why the highest tested threshold can recover some correct decisions relative to 0.70. It also shows why reporting only accept/reject rates would hide important behavior.

Adding a 0.08 margin changes none of the recorded strict two-frame outcomes. That result reflects this fixture construction: the highest-scoring accepted identity is generally well separated from the second-best identity, even when the highest identity is semantically wrong. A margin cannot repair that kind of error. Future benchmarks should separately include close competing scores before drawing conclusions about margin utility.

### 5.5 Lookup timing and cost

| Roster identities | Templates | Median lookup | 95th percentile |
|---:|---:|---:|---:|
| 10 | 30 | 0.022 ms | 0.029 ms |
| 40 | 120 | 0.084 ms | 0.088 ms |
| 100 | 300 | 0.208 ms | 0.246 ms |
| 250 | 750 | 0.722 ms | 0.822 ms |

![Measured CPU lookup timing](figures/lookup_latency.png)

Lookup time grows with the roster in this host implementation. At the intended illustrative scale of 40 identities, the measured lookup is short relative to the assumed frame interval. However, the implementation uses Python and NumPy with identity-wise maximum aggregation; Android uses different execution and storage behavior. These values cannot be substituted for neural inference time, mobile battery cost, or camera-to-lens latency. They only indicate the cost of this specific scoring operation on the recorded host.

The benchmark makes zero provider API calls and consumes zero provider tokens, giving a zero per-call provider fee for this experiment. This is not a claim that the complete project is free to build or operate. Hardware, engineering time, hosting allowances, model inference, and energy were not priced. We report that boundary instead of treating an unused API as an end-to-end cost advantage.

### 5.6 Error analysis and engineering themes

![Correctness by fixture condition](figures/condition_errors.png)

The case review identifies four engineering themes. State continuity is a correctness concern: failed processing must not silently preserve evidence that the interface describes as consecutive. Persistent confusion is a representation concern: repeated high similarity can remain wrong. Early commitment is a temporal concern: the first accepted identity can prevent later evidence from correcting the episode outcome. Metric interpretation is an evaluation concern: rejection policies and ground-truth labels encode different goals.

These themes come from inspecting deterministic traces and outcome categories. They are qualitative engineering observations, not interview themes or participant trust findings. The browser replay makes them inspectable by displaying the candidate, streak, per-frame similarity, and final outcome. It deliberately includes persistent false acceptance rather than showing only a successful recognition path. That design makes the deployed artifact useful for discussing the actual evidence.

## 6. Limitations and Ethics

The largest limitation is construct validity. Generated vectors bypass the detector and embedding model, and the experiment deliberately chooses similarity distributions and error durations. Its percentages describe those choices. No claim is made about real faces, natural image quality, physical distance, demographic performance, or prevalence of a failure mode. An established image benchmark and a consented device study would answer different questions and remain necessary before operational deployment.

The reference also simplifies the source to first confirmation. It does not model the largest-face selection when multiple people appear, eight-second card persistence, dismissal, concurrency, display failures, or application lifecycle transitions. The portable tests and successful source assembly do not establish that the updated Android project compiles or behaves correctly on glasses. Historical Checkpoint 3 tests involve a different revision and are not counted as current experimental runs.

Consent must be more than a label on the project. The current Android README lists a consent screen as planned, and stored profiles do not independently prove an informed agreement. Real deployment needs explicit enrollment, understandable withdrawal, deletion verification, retention limits, and attention to bystanders. Local encryption helps protect stored data but does not resolve those obligations. Model provenance and SDK licensing also require verification before redistributing a complete runnable recognition package.

Bias analysis is absent because the fixtures contain no demographic attributes or actual people. That avoids collecting biometric data for this experiment, but also prevents any fairness conclusion. Unknown-person rejection, accessibility of the phone and lens interface, and the social consequences of mistaken naming require direct study. An operator should treat a proposed identity as uncertain, and consequential action should require an independent check.

The generative component has additional boundaries. The historical speech workflow constrains quotes and requires review, but it can still face transcription errors, incomplete redaction, and inappropriate user edits. Those risks were not re-evaluated here and cannot be dismissed by the matching benchmark. Keeping the components and claims separate is an important ethical practice in reporting a system whose development crossed multiple prototypes.

## 7. Conclusion

Checkpoint 4 turns an incomplete deliverable structure into a reproducible evaluation package and a public policy replay. The controlled study identifies an invalid-frame state-retention problem, supports a narrow reset patch, and documents the trade-offs of confirmation length and threshold selection. It also shows that persistent confusers remain a serious failure mode even when multiple frames agree.

The appropriate conclusion is bounded. Name Check's matching policy can be executed, inspected, and compared under released conditions; its real-world recognition quality and interaction value have not been established by this experiment. The next research step is to establish model provenance, validate the Android build, calibrate against consented image data, and collect physical end-to-end timing before a user study. The released scripts, outcomes, charts, and interactive replay make that next evaluation easier to audit and extend.

## References

Liu, X., Lee, D., Gonzalez, E. J., Gonzalez-Franco, M., & Suzuki, R. (2026). *VisionClaw: Always-on AI agents through smart glasses* (arXiv:2604.03486). arXiv. https://doi.org/10.48550/arXiv.2604.03486

Schroff, F., Kalenichenko, D., & Philbin, J. (2015). FaceNet: A unified embedding for face recognition and clustering. In *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition* (pp. 815–823). https://doi.org/10.1109/CVPR.2015.7298682

Wang, B., Liu, Y., Newman, B., Fernandes, A. S., Wang, Z., Cavin, R., Cox, M. A., Rajanna, V., Bolte, T., Hunfalvay, M., Bagci, U., & Proulx, M. J. (2026). *GazeMind: A gaze-guided LLM agent for personalized cognitive load assessment* (arXiv:2605.05790). arXiv. https://doi.org/10.48550/arXiv.2605.05790

Yang, B., Xu, L., Zeng, L., Guo, Y., Jiang, S., Lu, W., Liu, K., Li, Y., Jiang, X., Xing, G., & Yan, Z. (2026). *ProAgent: Harnessing on-demand sensory contexts for proactive LLM agent systems in the wild* (Version 2; arXiv:2512.06721). arXiv. https://doi.org/10.48550/arXiv.2512.06721

## Appendices

### A. Reproducibility and source map

Run instructions and the pinned environment are in [evaluation/README.md](../Checkpoint%204/evaluation/README.md). The release includes [fixture metadata](study_materials/fixtures/manifest.json), [raw outcomes](results/episode_results.csv), [summary and uncertainty estimates](results/summary.json), [portable test output](results/policy-tests.txt), and [source-assembly output](results/android-assembly.txt). Figures regenerate from the saved summary. The architecture overview is provided in [study materials](study_materials/PROTOCOL.md).

### B. Historical prompts and questionnaires

The current policy experiment uses no LLM prompts and collects no survey responses. The historical [speech summary prompt](../checkpoint3/app/speech/summary_prompt.txt), [schema](../checkpoint3/app/speech/output_schema.json), and [prompt regression cases](../checkpoint3/app/prompts/regression_cases.json) remain inspectable. The supplementary [device validation protocol](study_materials/DEVICE_PROTOCOL.md) includes task prompts and a survey for future real-user validation; it is a protocol artifact, not evidence that participants completed it.

### C. Team and evidence provenance

The team previously described Aman as leading prototype work with Steven providing technical support, Min as coordinating research, paper preparation, documentation, and communication, and Neha as collaborating on research, reviewing materials, and adding ideas. These role descriptions provide context and are not a quantitative contribution audit. This report and artifact package were prepared with AI assistance; experiments execute released code, while reported device limitations and historical implementation details are distinguished from new measurements.
