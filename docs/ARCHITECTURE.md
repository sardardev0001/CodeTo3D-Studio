# Architecture

```mermaid
flowchart LR
  UI[Offline WebGL2 / optional Next.js] --> API[Loopback FastAPI]
  API --> P[Local project store]
  API --> J[Build scheduler]
  J --> W[Separate trusted engine process]
  W --> G[GLB / OBJ / native files]
  G --> UI
  API --> A[Optional AI proposal provider]
```

`src/codeto3d/core.py` is responsible for projects, revisions, snapshots, workers and build outputs. `geometry.py` implements the minimal independent mesh engine. `engine_scripts/` contains the three runner types; Geometry Nodes uses the Blender runner. `api.py` serves the local browser and HTTP API, guarded by a session token and host/origin checks. `ai.py` returns proposals only. `apps/studio` and `apps/desktop` are optional, unverified candidates. `examples/` contains sample scripts and Native-generated output. Native uses Y-up, right-handed metres. Blender conversion maps Y-up to Z-up; verify it against a real supported version.

The source and JSON parameters/tracks are authoritative. A successful build writes immutable output under its own build ID; the latest preview pointer only changes if the project's revision still matches. Failed builds keep previous output. A checkpoint is a source/parameter snapshot, not a full filesystem backup. Local JSON is currently used instead of a DB. Multi-file editing, advanced asset management, animation, procedural graph editing and OS isolation are future work.
