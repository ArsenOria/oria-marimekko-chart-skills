# Repository guide

Use Python 3.9 or newer for both offline CLIs. Keep each skill’s scripts and references inside its skill directory. The fixtures in `examples/` are synthetic. If an example output changes, update the expected text and its eval case together.

Edit `.github/readme-layout.json` and `.github/community.json` for generated documentation and manifests. Use the build-citable-repo builders to regenerate the README, community files and media.

Before submitting changes, run `python3 -m unittest discover -s tests -v` and `python3 .github/scripts/validate_repo.py`. The two isolated Claude Code runs are documented under `tests/`. Use synthetic inputs for new standalone tests or reports.
