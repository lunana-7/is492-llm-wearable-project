# Third-party provenance

The Android sources derive from Meta's CameraAccess sample and retain their existing source headers and developer terms. The source-assembly helper copies the repository's corresponding LICENSE and NOTICE into its generated output. It does not change those terms or claim they are MIT-licensed.

The historical face-model binary in checkpoint3 has not been assigned a verified model card, training dataset, or redistribution license in the repository. It is not copied automatically into the assembled CP4 project or into the public browser deployment. A FaceNet citation describes the architectural literature and is not a provenance assertion about that binary.

ML Kit, TensorFlow Lite, Jetpack/Compose, NumPy, Matplotlib, and their dependencies retain their upstream licenses. Pinning evaluation dependencies does not relicense them. The public demo uses native browser APIs and system fonts; it loads no external face images or learned weights.

New evaluation/demo source and generated synthetic artifacts are covered by LICENSE-EVALUATION. Scholarly references remain their respective authors' works; the report summarizes and cites them rather than distributing new copies of their papers.
