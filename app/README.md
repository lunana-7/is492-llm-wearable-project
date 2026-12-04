# Name Check application package

The deployed browser app source is in `web/` and is mirrored from `Checkpoint 4/app/web/`. It uses static HTML/CSS/JavaScript and released synthetic scores; no backend, account, API key, camera, or model is required.

From the repository root:

```sh
python3 -m http.server 8094 --directory app/web
```

Public demo: https://namecheck-mink4-cp4.minkxyz.chatgpt.site

The separate Android source and assembly instructions are in [`Checkpoint 4/app`](../Checkpoint%204/app/README.md). It retains the Meta sample/SDK licensing and requires a separately verified model, local Android tooling, and device credentials. This package does not claim that Android compilation or physical recognition was verified for CP4.

To regenerate the root mirror after editing the authored checkpoint folder, run `python3 "Checkpoint 4/evaluation/sync_deliverables.py"`.
