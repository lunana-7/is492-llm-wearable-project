# Android source assembly

The teammate's Checkpoint 4 Kotlin sources remain in `../ui`, `../camera`, etc. They were uploaded without a manifest, resources, Gradle wrapper, or dependency catalog. `assemble_project.py` combines those sources with the repository's existing CameraAccess build scaffolding into a separate output folder. It does not change the historical checkpoint3 project.

From the repository root:

```sh
python3 "Checkpoint 4/app/android/assemble_project.py" --out /tmp/namecheck-android
```

To supply model weights you are authorized to use, add `--model /absolute/path/to/face_model.tflite`. The expected input is a float RGB image, and the supplied code inspects the input/output tensor shapes at runtime. The prototype defaults are 160×160 and 128 dimensions. Verify that preprocessing (per-image standardization) matches the chosen model's training convention.

The historical `checkpoint3/app/CameraAccess/app/src/main/assets/face_model.tflite` exists in this repository, but its origin, training data, license, and exact model identity have not been established. The assembly script does not copy or redistribute it automatically. The FaceNet paper is architectural background, not proof of this binary's provenance or performance.

Open the generated project with Android Studio, configure an Android SDK with API 36, and use JDK 17–21. For Meta SDK packages, set `GITHUB_ACTOR` and `GITHUB_TOKEN` in your local build environment with the package access required by Meta. Configure the Developer Center application/client values in an untracked `local.properties`, then run `./gradlew assembleDebug`. Do not put credentials in Git, the public demo, reports, or logs. Meta SDK use remains subject to its own developer terms.

## Verification status

Source assembly was executed successfully for this checkpoint and its output manifest was checked. Android compilation, model inference, Meta registration, camera/display interaction, and physical-glasses evaluation were not executed in the CP4 environment. There is no JDK installed in this execution environment and no physical device attached. Earlier CP3 test records concern a different revision and are not counted as CP4 results.

The CP4 patch resets the confirmation streak after a frame-copy failure or unusable crop in `LiveRecognizer.kt`. Twelve portable policy tests cover the matching/gating reference behavior, including the interrupted-frame counterexample. They do not replace a Kotlin instrumentation test or establish full parity with camera/display lifecycle behavior.
