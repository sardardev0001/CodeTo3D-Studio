# Contributing
Thank you for helping improve CodeTo3D Studio. This is a pre-1.0 preview; please check [the roadmap](ROADMAP.md) and [release status](docs/RELEASE_STATUS.md) first.

1. Fork the repository and create a focused branch.
2. Create a virtual environment, then `python -m pip install -e ".[dev]"`.
3. Run `python -m pytest -q`. For UI changes, run the browser smoke test and attach evidence.
4. Keep changes small, testable and documented. Do not commit workspaces, credentials, engine binaries, caches or generated dependency trees.
5. Open a pull request using the template. Explain what was actually tested and what remains blocked.

Use conventional commit messages (e.g. `fix(core): validate output metadata`). Report security concerns privately, not in public issues. Never run unreviewed model scripts. By submitting a contribution you agree to license it under the repository license, once approved by its owner.
