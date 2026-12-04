# Supplementary device and user-validation protocol

**Status:** protocol for a separate future study. No participant responses, SUS scores, real-face accuracy, or device latency results are claimed in Checkpoint 4's synthetic Track B experiment.

## Enrollment and consent procedure

Recruit adults from the intended small-group setting voluntarily. Explain exactly which face image, template, thumbnail, name, and description would be stored, who can access them, where processing occurs, how long data remains, and how to withdraw. Obtain the institutionally appropriate consent before collecting anything. Do not enroll bystanders. Use a pseudonymous trial ID in exported results and keep the identity mapping separately under restricted access. The existing prototype's enrollment UI is not treated as proof of this procedure.

## Task battery

1. Enroll one consenting profile and review every stored field.
2. Recognize the enrolled person under recorded distance and lighting conditions.
3. Present an unenrolled, consenting test participant and verify abstention.
4. Switch between two enrolled people and record wrong identities and stale cards.
5. Obscure the camera briefly between potential matches and inspect confirmation reset.
6. Stop recognition, delete a profile, restart, and verify that the deleted person is no longer matched.
7. If separately enabled, review a speech draft, edit it, approve storage, then delete it.

## Metrics and logging

Record the number of attempted/completed trials, correct matches, wrong matches, unknown rejection, missed matches, time to first correct card, time to clear, and task completion. Preserve a failure log including no-face/crop failure/transport failure classifications. Use monotonic timing and record camera, detector, embedding, matcher, and display boundaries separately. Phone-side `RecogTiming` alone is not camera-to-lens latency. Report hardware, firmware, roster size, model hash, image conditions, and warm-up state.

## Optional post-task questionnaire

Use the standard ten SUS statements with the published scoring method only if administering the full instrument. Do not invent a SUS score or relabel a different questionnaire as SUS. For a short custom 1–5 agreement survey, use the following clearly labeled items instead:

- The displayed reminder helped me complete the task.
- I understood when the system was uncertain.
- I could stop recognition and remove my information easily.
- I felt comfortable with how my information was handled.

Open-ended prompts: What was confusing? Describe a wrong or delayed result. What information would you want hidden? What would make you decline enrollment? What action did you take when the displayed identity looked wrong?

## Analysis and release rules

Report cohort size, inclusion criteria, withdrawals, task success denominators, medians/distributions, and uncertainty appropriate to the sample. Analyze interviews using a stated coding procedure. Release only authorized, de-identified artifacts, never raw private rosters or face images by default. Separate observed themes from proposed design improvements. Obtain team and institutional review appropriate to the study before recruitment.
