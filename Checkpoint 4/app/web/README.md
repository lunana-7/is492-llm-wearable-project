# ContextLens policy replay

A buildless browser demo of the measured matching/confirmation policy. It replays eight recorded synthetic episodes from the released vector fixtures and displays the actual Track B benchmark results. No camera or microphone permissions, real profiles, account login, cookies, local storage, API keys, or model calls are required. The scope acknowledgement is about understanding synthetic fixtures, not biometric enrollment consent.

Serve this folder with a static HTTP server (for example `python3 -m http.server 8094`), then open `http://localhost:8094`. A server is needed for the local JSON fetches; opening `index.html` directly with `file://` will not load the data reliably. Production is a static Sites deployment. The hosted bundle contains this source plus the released summary and demo cases.

The replay's frames use the benchmark's assumed 100 ms interval. Wall-clock playback is slowed for inspection and is not a latency measurement. The unknown and wrong-profile outcomes are deliberately visible, including persistent confusers. The demo does not use a neural face model or communicate with glasses.
