# Release status — v0.1.1
**Public preview candidate, not 1.0 or a production-certified application.**

| Gate | Result | Evidence |
|---|---|---|
| Core regression | PASS | Python 3.13.5, 16 pytest cases including original 8, actual Native subprocess builds and downloads, malformed request/GLB/AI response regressions |
| JavaScript syntax | PASS | Node 22.16.0: main.cjs, app.js, viewer.js |
| Python distribution | PASS | Built wheel offline using existing setuptools; checked wheel ZIP, package resources; installed to separate directory |
| Installed wheel HTTP smoke | PASS | Started actual loopback server from installed wheel, health and HTML returned, created Native project, built and downloaded GLB |
| Browser E2E | BLOCKED | Chromium navigation to local URL returned ERR_BLOCKED_BY_ADMINISTRATOR; browser smoke script and manual Actions workflow included, not passed |
| npm / Next / Electron | BLOCKED | npm registry ping EAI_AGAIN; no valid lockfile, typecheck, desktop build or audit |
| Blender / Geometry Nodes / Houdini | BLOCKED | External programs absent; adapters and example scripts only |
| AI real provider / MCP | NOT RUN | AI mock test only; optional MCP prototype |
| Windows / Installer | NOT RUN | Windows CI authored, not executed on GitHub; no installer produced |
| Dependency security audit / license review | NOT RUN | Offline environment, audit workflow supplied; owner must approve proposed MIT license |
| OS code sandbox / full production scope | NOT IMPLEMENTED | Trusted arbitrary Python execution remains a core constraint |

Public archive excludes the user's private engineering standard and toolkit, repository clones, credentials, caches, venv, and dependency trees. No external source was deliberately vendored. MIT is proposed, not a claim that the owner has already approved the license. Perform a full dependency/license/secret review before release. No GitHub repository was created, modified, or pushed.

Follow [PUBLISHING.md](PUBLISHING.md) and [REQUIREMENTS_MATRIX.md](REQUIREMENTS_MATRIX.md). Test current Windows and Linux CI, browser UI, external engines and real AI before increasing maturity claims. See [ROADMAP](../ROADMAP.md).
