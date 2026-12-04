# Name Check: Checkpoint 4 artifacts

Name Check is the Android wearable prototype developed from the team's earlier ContextLens project. It matches an enrolled face against a local roster and sends a name/description card to a Meta Ray-Ban Display lens. Checkpoint 4 adds a reproducible **synthetic matching-policy benchmark** and an interactive public replay.

## Start here

- [Final report](../docs/FINAL_REPORT.md): scope, related work, eight ablations, measured results, limitations, and references.
- [Public demo](https://namecheck-mink4-cp4.minkxyz.chatgpt.site): generated signals and first-confirmation decisions. No camera/model access or real personal data.
- [Benchmark and run commands](../evaluation/README.md).
- [Android source assembly and requirements](android/README.md).
- [Live deployment details](../LIVE_DEPLOYED_URL.md).

## What is included

| Artifact | What it establishes |
|---|---|
| `MainActivity.kt`, `camera/`, `stream/`, `wearables/`, `mockdevicekit/`, `ui/` | The teammate's latest Android source, with the CP4 invalid-frame reset patch. |
| `web/` | A buildless browser application replaying released synthetic similarity scores. |
| `android/assemble_project.py` | Creates a standalone source project from tracked build scaffolding, manifest/resources, and CP4 Kotlin files. |
| `../evaluation/` | Reproducible generator, matcher/gate reference, benchmark runner, plots, and twelve behavior tests. |

## Implementation and evidence boundaries

The current recognizer uses ML Kit detection, a TFLite embedding model interface, cosine matching, a provisional threshold of 0.60, and a two-frame confirmation rule. Invalid frame copies/crops now reset candidate state. A name-card interval is configured as eight seconds. Configuration values are not hardware measurements.

The CP4 experiment evaluates the matcher and first-confirmation policy on generated normalized vectors. It does not establish real-face accuracy, demographic performance, inference speed, physical range, or camera-to-lens latency. No user study was conducted for the released CP4 results. The Android source project was assembled, but the updated Android application was not compiled or tested on hardware in this environment.

## Android model and build provenance

The original flat CP4 source upload lacked a Gradle project and model provenance documentation. The assembly tool uses this repository's existing CameraAccess build scaffolding to make the expected source layout explicit. Supply model weights you are authorized to use; the script deliberately does not copy the historical model automatically because its origin, training data, and redistribution license are unverified.

Meta SDK packages and inherited CameraAccess code remain subject to Meta's terms and notices. Newly authored policy-evaluation and browser-demo code is covered separately in `../LICENSE-EVALUATION`. The package does not claim that proprietary SDKs or unidentified model weights have been relicensed as open source.

## Privacy and known limitations

The source uses local AES-GCM roster storage with Android Keystore, but consent UI, deployment governance, retention/deletion verification, plaintext fallback behavior, and model provenance still need review before a real biometric deployment. The current Android code does not make an enrollment agreement implicit merely by saving a profile. Voice launch and physical display integration were not reverified for CP4.

The browser demo uses fictional profiles, loads only static fixture/result files, and keeps replay state in memory. Its acknowledgement checkbox explains the synthetic scope. It is not a replacement for informed biometric consent.
