# Name Check — Consent-Based Face Recognition for Meta Ray-Ban Display

An Android app that lets a professor (or conference host) see the **name, description and photo of an enrolled, consenting person on the lens of Meta Ray-Ban Display glasses**. The glasses camera streams video to the phone, the phone recognizes the face on-device, and the result is sent back to the glasses lens.

> Built on Meta's open-source **CameraAccess** sample for the Meta Wearables Device Access Toolkit (DAT). The Android module is still called `CameraAccess`; the app name registered in the Meta Wearables Developer Center is **Name Check**.

**Course:** IS 492 — Generative AI & Human-AI Systems, University of Illinois Urbana-Champaign (Checkpoint 4)
**Team:** _<add team member names>_

---

## 1. What it does

1. **Enroll** people who have agreed to it: capture a photo with the glasses, type a name and description, press **Save**.
2. **Start recognition** on the phone. The glasses camera streams to the phone.
3. When an enrolled person is in view, their **photo, name and description appear on the glasses lens**. The name clears after 8 seconds and scanning continues for the next person.
4. Press **Close recognition** to stop. The lens goes back to normal.

Intended use: small groups at **short range (about 0.5–1 m)**, e.g. a class of 40–50 students at roll call, or a conference table.

## 2. How it works

```
Meta Ray-Ban Display ──video stream (Bluetooth)──▶ Phone app
                                                     │
                       frame copy (PixelCopy, 512 px wide)
                                                     │
                       ML Kit face detection (fast mode, on-device)
                                                     │
                       FaceNet TFLite embedding (160×160 → 128-d, L2-normalized)
                                                     │
                       cosine similarity vs. encrypted roster  (threshold ≈ 0.60)
                                                     │
                       2 matching frames in a row → confirmed
                                                     │
Meta Ray-Ban Display ◀──DAT Display API (photo + name + description)──┘
```

- **No cloud AI and no API keys for recognition.** Detection and recognition run entirely on the phone.
- **Roster storage:** names, descriptions, face templates (numbers) and a small 200×200 face thumbnail are stored in `SharedPreferences`, **encrypted with AES-GCM using a key in the Android Keystore**. Nothing is uploaded.

## 3. Feature status

| Feature | Status |
|---|---|
| Live video stream from glasses to phone | Working |
| On-device face detection + recognition | Working |
| Name, description and photo shown on the lens | Working |
| Start / Close recognition buttons (stays on until closed) | Working |
| Enroll with one **Save** button, choose the display photo | Working |
| Encrypted local roster, roster list with delete | Working |
| Latency timing logs (`RecogTiming`) | Working |
| Voice start ("Hey Meta, open Name Check") | **Not working** — see Known limitations |
| Attendance log + CSV export, confidence levels, preferred pronunciation, consent screen | Planned |

## 4. Requirements

**Hardware**
- Meta Ray-Ban Display glasses (firmware V128 or newer), battery above 10%, Wi-Fi on
- Android phone with the **Meta AI** app (V290 or newer), Bluetooth on. Tested on a Samsung Galaxy S21 FE (Android 16)

**Software**
- Android Studio (current stable) with **JDK 17–21** as the Gradle JDK (JDK 25 fails with the bundled Gradle 8.14.1)
- A GitHub account and a **personal access token with `read:packages`** (the Meta SDK is downloaded from GitHub Packages)
- A project in the [Meta Wearables Developer Center](https://wearables.developer.meta.com) (free)

## 5. Setup

### 5.1 Get the code
```bash
git clone https://github.com/lunana-7/is492-llm-wearable-project.git
cd "is492-llm-wearable-project/Checkpoint 4/app"
```
Open this folder in Android Studio (**File → Open**) and let Gradle sync.

### 5.2 Set the Gradle JDK
**File → Settings → Build, Execution, Deployment → Build Tools → Gradle → Gradle JDK** → choose a JDK 17–21.

### 5.3 Create `local.properties`
Copy `local.properties.example` to `local.properties` (it is git-ignored — **never commit it**) and fill in the values:

```properties
sdk.dir=C\:\\Users\\YOUR_NAME\\AppData\\Local\\Android\\Sdk
github_token=YOUR_GITHUB_TOKEN
mwdat_application_id=YOUR_APPLICATION_ID
mwdat_client_token=YOUR_CLIENT_TOKEN
```

- `github_token`: GitHub → Settings → Developer settings → Personal access tokens, scope `read:packages`.
- `mwdat_application_id` / `mwdat_client_token`: from your project in the Meta Wearables Developer Center → **Configuration**.

### 5.4 Configure the Developer Center project
1. **Configuration → Android:** set the **Package** to `com.meta.wearable.dat.externalsampleapps.cameraaccess` and the **App signature** to the SHA-256 of your signing certificate in **base64url without padding**. Get the SHA-256 with `.\gradlew signingReport` (variant `debug`), then convert the hex fingerprint to base64url.
2. **Permissions:** enable **Camera access** and add a rationale. Microphone can stay off.
3. **Product listing:** set the app name and icons (PNG, 1024×1024), plus privacy policy and terms links.
4. Create a **version** and assign it to a **release channel** (e.g. `Test`). After any change, create a new version.

### 5.5 Add the face model
The recognizer needs a FaceNet TFLite model at
`app/src/main/assets/face_model.tflite` (input 160×160×3, output 128-d).
_<state where the model came from and its license; if it is not in the repo because of file size, describe how to download it>_

### 5.6 Prepare the glasses and phone
1. Pair the glasses with the phone in the **Meta AI** app.
2. In Meta AI turn on **Developer Mode** (Settings → App Info → tap the version number 5 times).
3. Install the developer toolkit on the glasses if the Meta AI app asks.

### 5.7 Build and run
1. Plug in the phone (USB debugging on), pick it in the device dropdown, press **Run**.
2. Open the app and press **Register / Connect**; approve in Meta AI.
3. Wear the glasses and wait until the app shows them as connected.

Command-line build:
```bash
./gradlew assembleDebug        # Windows PowerShell: .\gradlew assembleDebug
```
The APK is in `app/build/outputs/apk/debug/`.

## 6. Using the app

| Step | Action |
|---|---|
| Enroll | Start a session, press the photo button, type **Name** and **Description**, check the *Photo that will be saved* preview, press **Save**. Only enroll people who agreed. |
| Recognize | Press **Start recognition**. Look at a person from about 0.5–1 m. |
| Choose display photo | When capturing extra photos of the same person, untick *Use this photo as the display photo* on the ones you don't want shown. |
| Manage roster | **Roster** button (top left): list and delete people. |
| Stop | Press **Close recognition**. |

## 7. Privacy and ethics

- Face recognition is **biometric processing**. Laws such as Illinois BIPA and the GDPR require informed, written consent. **Enroll only people who have agreed, and tell them what is stored and how to be removed.**
- Data stays on the phone, encrypted. Delete a person in the roster, or clear app data, to remove them.
- The app is not designed to identify strangers. It only matches people already enrolled.
- Follow Meta's [Acceptable Use Policy](https://wearables.developer.meta.com/docs/develop/dat/acceptable-use) for the toolkit.
- Possible bias: face recognition accuracy varies with lighting, angle, glasses/headwear and skin tone. A false match shows the wrong name, so treat the display as a hint, not proof of identity.

## 8. Known limitations

- **Voice launch does not work.** "Hey Meta, open/start Name Check" never reaches the app. Voice invocation is a beta Meta feature, only validated in English (US) from a release channel with Developer Mode off, and a known `0xd010 BAD_REQUEST` problem is reported on Ray-Ban Display. The app's code listens for it, but recognition is started with the phone button.
- **Range:** the glasses stream is about 504 px wide, so recognition is reliable only at short range (roughly 0.5–1 m).
- **Latency:** the glasses' video stream and lens updates add delay that the app cannot remove. Use the `RecogTiming` log to see the phone-side cost per frame.
- **Display limits:** each lens update replaces the whole screen; the lens dims after 20 s and sleeps after 25 s; photo capture and live stream cannot run at the same time.
- **Single roster per phone:** the roster is not shared between devices.
- Uses beta APIs from DAT 1.0.0.

## 9. Troubleshooting

| Symptom | Try |
|---|---|
| Gradle sync fails with JVM error | Set Gradle JDK to 17–21 |
| Cannot download the Meta SDK | Check `github_token` has `read:packages` |
| "Session ended by device" | Wear the glasses, battery > 10%, Wi-Fi on, firmware V128+, reboot glasses, Developer Mode on |
| No Start button in the app | Register again; make sure the glasses show as connected |
| "Error loading this integration" / "Attestation failed" | Package, app signature, Application ID or Client Token do not match the Developer Center |
| Device offline in Android Studio | Reconnect USB, accept the debugging prompt, set File transfer mode |
| Name does not appear on the lens | Check Logcat tag `DisplayHelper`; confirm Display is attached after the session starts |

Measure speed: Logcat filter `RecogTiming` shows `grab / detect / embed+match / total` in milliseconds.

## 10. Project structure

```
Checkpoint 4/app/
├── README.md
├── local.properties.example
├── build.gradle.kts, settings.gradle.kts, gradle/libs.versions.toml
└── app/src/main/
    ├── AndroidManifest.xml
    ├── assets/face_model.tflite
    └── java/com/meta/wearable/dat/externalsampleapps/cameraaccess/
        ├── MainActivity.kt            # SDK init, permissions, voice stream
        ├── camera/                    # session + stream view model (Meta sample)
        ├── wearables/                 # registration view model (Meta sample)
        └── ui/
            ├── CameraScreen.kt        # main screen, Start/Close recognition
            ├── CapturePreviewScreen.kt# enroll screen (Save button, photo preview)
            ├── LiveRecognizer.kt      # frame loop: grab → detect → embed → match → lens
            ├── RecognitionControl.kt  # recognition on/off state
            ├── FaceDetectorHelper.kt  # ML Kit face detection
            ├── FaceEmbedder.kt        # FaceNet TFLite embedding
            ├── RosterStore.kt         # roster + thumbnails (encrypted)
            ├── RosterCrypto.kt        # AES-GCM with Android Keystore
            ├── RosterDialog.kt        # roster list / delete
            ├── DisplayHelper.kt       # glasses lens output (DAT Display API)
            └── VoiceTrigger.kt        # voice-launch hook
```

## 11. Key dependencies

- Meta Wearables DAT SDK 1.0.0 (`mwdat-core`, `mwdat-camera`, `mwdat-display`, `mwdat-mockdevice`)
- Google ML Kit Face Detection 16.1.7
- TensorFlow Lite 2.14.0
- Jetpack Compose, Kotlin

## 12. License and attribution

Based on Meta's CameraAccess sample (Meta Platforms, Inc.). The original source headers and license terms are kept. _<add your team's license for the new code>_

## 13. Reproducing the evaluation

_<describe the evaluation protocol here or link to `/docs/FINAL_REPORT.md`: participants/roster size, distances, lighting, accuracy and latency results, and how to rerun them>_
