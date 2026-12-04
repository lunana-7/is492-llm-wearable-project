# Speaking plan

## Slide 1 — 30 seconds

“Our project is Name Check, the latest prototype in ContextLens. The wearable app aims to show a short profile card when an enrolled person is recognized. For this checkpoint, we focused on a narrower question: when should matching evidence be sufficient to show a name? Our new experiment uses generated vectors, so we will distinguish the policy findings from real-face accuracy and physical device performance.”

Show the deployed link and repository. Introduce the four team members without assigning speaking roles that the team has not agreed upon.

## Slide 2 — 70 seconds, including a 60-second demo

Explain the path from glasses video to phone detection/embedding, roster matching, confirmation, and a lens card. The green boxes identify the portion evaluated here.

Open the public demo. Acknowledge the synthetic scope. Keep the interrupted scenario at threshold 0.60 and two frames. With the source policy, advance three frames: a match, an unusable frame, then another match confirms a name. Switch to strict reset and advance through the sequence: it abstains. Finally select the persistent-confuser scenario and show that two strong but semantically wrong matches still produce a false acceptance. This is a policy replay, not live recognition through the glasses.

## Slide 3 — 50 seconds

“The released workload has 800 episodes, each with twelve frames. Five conditions represent known identities and three represent unknowns. We use 40 generated identities per seed and four seeds. The eight variants change the threshold, streak length, invalid-frame reset, or score margin. Each condition contains 100 episodes. The distributions deliberately stress different kinds of failure, so the resulting percentages describe those fixtures.”

Mention the raw outcomes and run scripts, and explain that a bootstrap resamples episodes rather than pretending every frame is independent.

## Slide 4 — 70 seconds

“F1 changes with the confirmation rule, but one score does not summarize safety. The source policy gets credit for interrupted known episodes even though it violates the intended consecutive-frame contract. Strict reset loses those nominal matches. Three-frame confirmation avoids the specifically constructed two-frame wrong-identity run, but it still accepts persistent unknown confusers. At threshold 0.60, both two-frame variants accept 100 of 300 unknown episodes.”

Explain the denominator and avoid presenting these rates as measured accuracy on people. If asked why the strict fix lowers F1, point to the label/contract distinction.

## Slide 5 — 55 seconds

Walk through the three observations: valid match at 0 ms, unusable frame at 100 ms, and valid match at 200 ms. These timestamps are assumed synthetic spacing. The source retains the first candidate and confirms. The patch resets candidate and streak after failed frame copies and unusable crops. Across all 100 interrupted fixtures, source confirms and strict reset abstains.

“These are engineering observations from trace inspection, not user interview themes. A correct final label does not prove that the system used the evidence promised by its interface.”

## Slide 6 — 55 seconds

State what the evaluation does not establish: physical recognition accuracy, demographic robustness, end-to-end latency, or user trust. The current Android sources were assembled into a build layout but were not compiled or exercised on glasses here. Model provenance and licensing remain a prerequisite for a redistributable recognition package. Local encryption does not replace informed consent, withdrawal, or retention rules.

Emphasize that the browser demonstration collects no biometric information and does not request camera access.

## Slide 7 — 55 seconds

“The recorded host median for matching at 40 identities is 0.083708 milliseconds, rounded to 0.084. That is a Python/NumPy lookup measurement over 200 runs after warm-up. It excludes the detector, embedding model, transport, and lens. We therefore cannot use it as a glasses response-time claim.”

Explain the engineering lessons: reset failed state explicitly, inspect errors by condition, publish denominators, and preserve raw outcomes. No provider API calls occurred in this benchmark, but that does not make hardware or development costs zero.

## Slide 8 — 55 seconds

“The current contribution is a specific state patch, a reproducible benchmark, and a public replay that exposes both useful behavior and failure. The next evidence layer is model provenance, a validated Android build, consented image calibration, physical timing, and observation of how people react to incorrect cards.”

Close with: “Repeated agreement helps with transient noise. Persistent confusers require stronger evidence.” Finish at approximately 7:20, leaving transition time before eight minutes.
