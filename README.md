<div align="center">
  <img src="docs/images/readme/en/01-hero.webp" alt="CodeTo3D Studio concept: a code editor, 3D castle viewport and animation timeline" width="100%" />

  <h1>CodeTo3D Studio</h1>
  <p><strong>Write code. Build worlds.</strong></p>
  <p>A local-first, code-first workspace for procedural 3D creation.</p>
  <p>
    <img alt="Version 0.1.1" src="https://img.shields.io/badge/version-0.1.1-blue" />
    <img alt="Public preview candidate" src="https://img.shields.io/badge/status-public%20preview-orange" />
    <img alt="Python 3.11 to 3.14" src="https://img.shields.io/badge/Python-3.11%E2%80%933.14-3776AB" />
    <img alt="Local first" src="https://img.shields.io/badge/architecture-local--first-00897B" />
    <img alt="Contributions welcome" src="https://img.shields.io/badge/contributions-welcome-brightgreen" />
  </p>
  <p><a href="README-fa.md">فارسی</a> · <a href="#quick-start">Quick start</a> · <a href="#contribute">Contribute</a> · <a href="ROADMAP.md">Roadmap</a> · <a href="docs/RELEASE_STATUS.md">Release status</a></p>
  <sub>Concept artwork, not a screenshot of the current application.</sub>
</div>

> **Development preview — v0.1.1.** The Native Python core has passed 16 regression tests in the recorded release environment, including real GLB/OBJ generation, basic translation animation and rollback. Browser E2E, external engines, real AI providers and desktop packaging are not yet verified. This is not a production-ready 1.0 release. [See the evidence and limitations.](docs/RELEASE_STATUS.md)

## Why CodeTo3D?

What if a 3D asset could be developed like software — built from readable code, parameterized, inspected, versioned and reproduced? CodeTo3D Studio aims to bring these steps into a single workspace, with optional AI assistance and real 3D engine integrations.

The project is intended for Python developers, technical artists, game developers and anyone interested in procedural geometry. The source, parameters and generated assets remain on the user's machine by default. Local modeling does not require an AI account or a cloud service.

![Concept overview of the intended modeling, preview, AI, animation and export workspace](docs/images/readme/en/02-features.webp)
*Product vision: the illustrated advanced editor, animation and export tools are not all implemented or validated in v0.1.1.*

## What works today?

| Capability | v0.1.1 status |
| --- | --- |
| Native Python geometry, real GLB and OBJ files, translation animation | Core tests pass |
| Local projects, build snapshots, cancellation and rollback | Core tests pass |
| Offline WebGL2 dashboard, object inspection, timeline | Source available; browser E2E pending |
| Blender Python and Geometry Nodes | Adapters and examples; real engine tests pending |
| Houdini Python/VEX workflows | Experimental adapter; compatible installation and license required |
| AI code proposals | Mock-tested; real provider pending |
| Next.js, Monaco, Three.js and Electron | Optional candidate source; unbuilt |
| MCP | Optional read-only prototype; untested |
| Full rigging, advanced materials, simulations and node editor | Roadmap |

**Try a real output:** [animated castle GLB](examples/native/output/preview.glb) · [OBJ geometry](examples/native/output/model.obj) · [Python source](examples/native/main.py) · [parameters](examples/native/parameters.json). These are actual Native-engine example files included in the repository, unlike the concept artwork below.

![Concept gallery of possible future procedural assets: castle, robot, tree and chest](docs/images/readme/en/08-asset-vision.webp)
*Illustrative target assets, not outputs verified or produced by this release.*

## Quick start

### Windows 10/11 — primary target

Requirements: Python 3.11–3.14 (3.13 recommended; 3.13.5 was used for the recorded core tests), a browser with WebGL2, and pip access for the initial dependency installation. Extract the source archive or clone the repository using GitHub's **Code** menu, then open PowerShell in its root.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows\setup.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows\start.ps1
```

Open [http://127.0.0.1:8765/](http://127.0.0.1:8765/). Keep the service on loopback; do not expose it to a LAN or the public internet. Windows CI and browser E2E are still pending in the recorded release.

The default workspace is `~/CodeTo3D/Projects`. To change it:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows\start.ps1 -Workspace 'D:\CodeTo3D\Projects'
```

If all dependencies and setuptools are already installed in the active environment, an offline editable install is possible with `python -m pip install -e . --no-deps --no-build-isolation`. Normal Native modeling needs no internet once dependencies are installed.

### Linux / macOS — developer path

The Linux core was tested; macOS and the complete UI are unverified.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m codeto3d.cli --no-browser
```

Open the same loopback URL in a browser.

## Build your first 3D asset

![Concept illustration of the intended code, build, preview, AI, animation and export workflow](docs/images/readme/en/04-workflow.webp)
*Workflow illustration; not all advanced steps shown are verified in the current release.*

1. Create a **Native Python** project. Start with the included castle script.
2. Select **Build** and explicitly approve execution only if you trust the source.
3. Inspect the result, orbit or zoom the viewport, and try wireframe mode.
4. Change the Python script or JSON parameters and rebuild. A failed build retains the previous successful preview.
5. Scrub the timeline; select an object, time in seconds and Y-up XYZ values, add a translation keyframe, then rebuild.
6. Export GLB or OBJ. Use checkpoints to restore source and parameter snapshots when needed.

The built-in engine is independent of Blender. It supports triangle meshes, boxes, cylinders, base colors and translation keyframes. Its current viewer handles uncompressed triangle GLB and simple transforms; texture, skinning, morph and complex animation support are limited. Try [the robot example](examples/native/robot.py) next.

## Architecture

![Concept diagram of the planned multi-engine studio architecture](docs/images/readme/en/03-architecture.webp)
*Target architecture. Advanced desktop, AI and engine integrations shown above are candidates, not verified platform support.*

The actual preview uses a loopback FastAPI service, a local JSON project store, separate trusted engine processes, and an offline WebGL2 UI. The optional Next.js/Three.js workspace and Electron shell are not built or validated in this release. Geometry Nodes is a Blender mode, not a separate runtime.

```mermaid
flowchart LR
    UI[Offline WebGL2 UI] --> API[Loopback FastAPI]
    API --> P[Local JSON project store]
    API --> J[Build scheduler]
    J --> W[Trusted engine process]
    W --> G[GLB / OBJ / native files]
    G --> UI
    API -. optional .-> A[AI code proposals]
```

Source and JSON parameters/tracks are authoritative. Successful builds write separate output folders; the latest preview advances only for a matching revision. Checkpoints are source/parameter snapshots, not full backups. See [architecture](docs/ARCHITECTURE.md) and [local-first ADR](docs/adr/0001-local-first.md).

## Engine integrations

![Concept overview of Blender, Geometry Nodes, Houdini and Native Python](docs/images/readme/en/05-engines.webp)
*Engine integration goals. Native Python is the tested core; Blender and Houdini require real installation tests.*

| Engine | Setup and scope |
| --- | --- |
| Native Python | Built in; no external 3D engine required. |
| Blender / Geometry Nodes | Install compatible Blender 4.x+ separately, configure its executable in the dashboard or set `CODETO3D_BLENDER`. Scripts use `build(params)`; the background wrapper targets BLEND, GLB and available FBX/OBJ. Not validated on a real installation. |
| Houdini | Configure a compatible `hython` and valid license. `build(params)` returns a SOP. Experimental glTF ROP adapter; parameter names and export compatibility need validation. |

No engine binaries or licenses are bundled. GLB is a preview/export artifact, not a replacement for a native BLEND or HIP project. See the [Blender](examples/blender/main.py), [Geometry Nodes](examples/geometry_nodes/main.py) and [Houdini](examples/houdini/main.py) examples.

## AI-assisted development

![Concept illustration of future AI agents, code review and iterative asset generation](docs/images/readme/en/06-ai.webp)
*Planned agent workflow; the current AI adapter proposes code and has only been mock-tested.*

In **Provider settings**, enter the actual model ID, optional key and an endpoint for a running OpenAI-compatible provider. For Ollama the example endpoint is `http://127.0.0.1:11434/v1`; an explicitly approved remote HTTPS endpoint is optional.

Save the source, send an instruction, review the proposed entire script, apply it to the editor, then explicitly build if trusted. The app does not persist the API key or automatically execute AI edits. Review source/logs before sharing them with a provider. The planned multi-agent workflow and visual review are contribution opportunities, not verified features.

For the optional read-only MCP prototype, install a compatible official `mcp` SDK, set `CODETO3D_HOME`, then run `python -m codeto3d.mcp_server`. It does not expose writes or builds and remains untested.

<details>
<summary><strong>Optional Next.js and Electron workspace (experimental)</strong></summary>

Node.js 22 LTS and npm registry access are required. Dependency pins, lockfiles, typecheck, build and audit remain to be verified.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows\setup.ps1 -WithDesktop
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows\start-desktop.ps1
```

For Next.js only, use `-WithStudio`, run the normal start script, and open `http://127.0.0.1:8765/studio/`. The fallback dashboard is available at `/`. The optional static workspace uses Three.js GLTFLoader/OrbitControls and local Monaco assets, but has a narrower UI than the intended product.

The candidate [packaging script](scripts/windows/package.ps1) is not evidence of a built installer. The frozen desktop backend still needs a Python executable for Native mode (`CODETO3D_NATIVE_PYTHON` or Python on PATH). External engines are not bundled.

</details>

## Contribute

**Help shape a code-first 3D IDE from the ground up.** The project welcomes small, testable improvements. You do not need to be a 3D expert to get involved.

| Area | Suggested contribution |
| --- | --- |
| Python / core | Add regression tests, improve build errors, validate metadata and exports. |
| Blender / Houdini | Run compatible real engines, document versions and licensing, report reproducible adapter issues. |
| Frontend / UX | Improve the offline viewer; validate Next.js/Monaco/Three.js; accessibility and RTL. |
| AI / MCP | Test real local providers, improve proposal validation, design permission-aware tools. |
| 3D / technical art | Add small, reproducible procedural examples and validate mesh/animation output. |
| QA / documentation | Run Windows and browser smoke tests, improve tutorials and translate docs. |

Start with [CONTRIBUTING.md](CONTRIBUTING.md), [ROADMAP.md](ROADMAP.md) and [release status](docs/RELEASE_STATUS.md). Browse **Issues** or suggest a focused task; these are proposed areas, not claims that labeled issues already exist.

1. Fork the repo and create a focused branch, e.g. `fix/glb-validation`.
2. Install development dependencies: `python -m pip install -e ".[dev]"`.
3. Add or update tests, run the relevant checks and document results.
4. Open a **pull request** explaining what changed, what passed and what is still blocked.

Please keep credentials, local workspaces, engine binaries, generated dependency trees and private toolkits out of commits. Follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report security concerns privately.

## Repository map

![Concept illustration of the source tree and development areas](docs/images/readme/en/07-structure.webp)
*Repository orientation; the actual paths and current module scope are listed below.*

| Path | Purpose |
| --- | --- |
| [`src/codeto3d/`](src/codeto3d/) | Core, API, geometry, AI adapter, worker scripts and offline UI |
| [`apps/studio/`](apps/studio/) | Optional Next.js editor and Three.js viewport candidate |
| [`apps/desktop/`](apps/desktop/) | Electron shell candidate |
| [`examples/`](examples/) | Native and external-engine scripts and actual sample outputs |
| [`tests/`](tests/) | Core and release regression tests |
| [`scripts/`](scripts/) | Windows setup, execution, packaging and browser smoke checks |
| [`docs/`](docs/) | Architecture, status, requirements and engineering guidance |
| [`.github/`](.github/) | CI workflows and contribution templates |

## Testing

Windows (after setup):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows\test.ps1
```

Linux / macOS developer environment:

```bash
python -m pytest -q
```

Optional browser smoke test:

```bash
python -m pip install playwright
python -m playwright install chromium
python scripts/qa/browser_smoke.py
```

Core CI is configured for Windows and Linux; browser, optional studio and dependency checks have manual workflows. These workflows were not executed on GitHub in the recorded release. Browser navigation was blocked in the build environment; npm registry access also failed. Do not equate source-only or mock tests with real engine verification. [Requirements matrix](docs/REQUIREMENTS_MATRIX.md) · [Release evidence](docs/RELEASE_STATUS.md).

## Roadmap

| Milestone | Target | Status |
| --- | --- | --- |
| 0.1.x | Native engine, local projects, GLB/OBJ, basic animation | Core tested; UI pending |
| 0.2 | Real Blender and Geometry Nodes integration | Pending engine tests |
| 0.3 | Professional editor and 3D workspace | Candidate source |
| 0.4 | AI provider validation and MCP | Prototype |
| 0.5 | Nodes, materials, textures and UV | Planned |
| 0.6 | Advanced timeline, rigging and animation | Planned |
| 0.7 | Optional licensed Houdini | Experimental |
| 0.8 | Asset library, LOD and render pipeline | Planned |
| 0.9 | Isolation, performance, packaging and audit | Pending |
| 1.0 | Verified production release | Not ready |

Milestones are targets, not release dates. See the [full roadmap](ROADMAP.md).

## Security and license

**Execution approval is not a sandbox.** Trusted scripts run with the current OS user's permissions. Separate processes, timeouts and cancellation do not restrict filesystem access. Never execute unreviewed downloaded or AI-generated scripts. The application is single-user, loopback-only by design, assumes trusted local users/processes, and has no production/security certification. Review [security details](docs/SECURITY.md) and the [security policy](SECURITY.md).

The repository includes a [proposed MIT license](LICENSE); the owner must approve it before public publication. Third-party dependencies retain their respective licenses; see [notices](THIRD_PARTY_NOTICES.md). [Publishing guide](docs/PUBLISHING.md) · [Engineering guidelines](docs/ENGINEERING_GUIDELINES.md) · [Changelog](CHANGELOG.md).

---

<div align="center">
  <strong>Write code. Build worlds. Build them together.</strong><br />
  If this direction interests you, consider starring the repository, sharing feedback or contributing a small improvement.
</div>
