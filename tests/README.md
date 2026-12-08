# Tests

Run the offline unit tests and exact-output evals from the repository root.

```sh
python3 -m unittest discover -s tests -v
python3 .github/scripts/validate_repo.py
```

The unit tests cover denominator choices, declared checks, precision, missing cells, measured zeros, invalid IDs and corrupted handoffs. Each skill ships trigger examples, synthetic eval fixtures and a recorded isolated Claude Code run.

- [Marimekko data check run](mekko-data-check/runs.md)
- [Marimekko chart brief run](mekko-chart-brief/runs.md)
