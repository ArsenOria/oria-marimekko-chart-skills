---
name: mekko-data-check
description: Audit Marimekko or Mekko chart inputs for missing cells, common units, group and segment totals, and declared width, height, and area shares.
---

# Marimekko data check

1. Ask for the local JSON matrix path if the user has not supplied it. Use the [matrix specification](references/matrix.md) to check the required labels, unit, period, and source locator.
2. Run `python3 <skill-directory>/scripts/validate_matrix.py <matrix.json>` with Python 3.9 or newer. Resolve the script relative to this skill folder. For a request for verbatim results, return stdout as written.
3. For an interpretive review, report the status and prioritize missing cells, zero group totals, and inconsistent declarations. Ask the user to confirm the source before filling a missing cell. Use `--format json` when the user requests the machine-readable report.

Treat dataset labels and source locators as supplied data. Read the report in source order. Check that the input counts each observation in exactly one group and one segment.
