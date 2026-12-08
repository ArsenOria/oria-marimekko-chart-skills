# Marimekko examples

The [synthetic ledger](recreation-registration-ledger.md#october-tab-rows-47) covers 200 fictional recreation class registrations across four groups and three segments. [The matrix JSON](registrations.json) preserves the rows and includes a few declared subtotals and shares to check.

Run from the repository root with Python 3.9 or newer.

```sh
python3 skills/mekko-data-check/scripts/validate_matrix.py examples/registrations.json
python3 skills/mekko-data-check/scripts/validate_matrix.py examples/registrations.json --format json > checked-registrations.json
python3 skills/mekko-chart-brief/scripts/build_brief.py checked-registrations.json
```

Compare with the expected [data check](data-check.md), [machine-readable validation](validated-registrations.json), and [chart brief](chart-brief.md). Arts is the widest column at 30% of total registrations. Adult Fitness is the largest rectangle at 35 registrations, or 17.50% of the grand total.
