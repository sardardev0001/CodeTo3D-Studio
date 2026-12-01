# Requirements / acceptance
Status definitions: PASS = executed relevant test, PARTIAL = subset/source only, BLOCKED = prerequisite missing, NOT_RUN = no executed test.

| ID | Requirement | Status | Evidence / remaining work |
|---|---|---|---|
| P01 | Create, edit, persist project | PASS | core HTTP test and reload |
| P02 | Execute real Python geometry | PASS | Native runner subprocess and real output |
| P03 | Failed build preserves last good | PASS | test_failed_build_preserves_last_good |
| P04 | Export GLB, OBJ | PASS | real bytes and parser test; broader validators outstanding |
| P05 | Translation animation, bake to GLB | PASS | native sample, API keyframe test |
| P06 | Checkpoint restore | PASS | full build/export/restore test |
| P07 | Cancel / missing engine | PASS | cancel and engine guard tests |
| P08 | Browser WebGL view, editor, timeline | PARTIAL | code + Node syntax checks; browser policy blocked E2E |
| P09 | Blender real builds and exports | BLOCKED | Blender unavailable; adapter + samples authored |
| P10 | Geometry Nodes | BLOCKED | Blender unavailable; node sample authored; full visual node editor missing |
| P11 | Houdini | BLOCKED | hython/license unavailable; experimental ROP adapter |
| P12 | AI proposals | PARTIAL | mock transport test, consent/validation; actual model call not verified |
| P13 | Multi-agent and MCP | PARTIAL | read-only MCP source; SDK integration not run; agents not implemented |
| P14 | Next/Monaco/Three | BLOCKED | npm registry DNS unavailable; source only, no lock/build/typecheck |
| P15 | Electron and Windows packaging | BLOCKED | source only; Windows/native tools absent |
| P16 | Full rigging, materials, UV, baking, simulation, rendering | NOT_RUN | planned, not implemented as GUI |
| P17 | Security baseline | PARTIAL | local token/origin/trust checks tested; OS sandbox and audits absent |
| P18 | Bilingual docs, basic EN/FA UI and themes | PARTIAL | offline UI strings included; full translation/visual accessibility not verified |
| P19 | Advanced IDE, assets, LOD, multi-file, timeline editor | PARTIAL | minimal source editor and inspector; advanced features deferred |
| P20 | Full 1.0 release | BLOCKED | all relevant gates must pass first |
