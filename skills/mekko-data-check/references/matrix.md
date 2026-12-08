# Marimekko matrix format

Use one JSON object with `title`, `period`, `unit`, `source`, `segments`, and `groups`. A source locator identifies a sheet, tab, query, or document passage that a reviewer can check.

- `segments` is an ordered array of objects with unique `id` and `label` fields. IDs start with a letter or digit and use letters, digits, hyphens, and underscores. Labels are unique ignoring case.
- `groups` is an ordered array of objects with the same ID and label rules. Each group has a `values` object keyed by segment ID. Each cell represents the same unit and period as the matrix. Optional group `unit` and `period` fields must match.
- Amounts are nonnegative plain decimals with up to 18 digits before the decimal point and six digits after it. Use JSON numbers or strings with the plain decimal spelling. Use an explicit zero for a measured zero and a missing key or `null` for missing data.
- Optional check fields are `declared_total` at the matrix or group level and `declared_segment_totals` at matrix level. Use `declared_width_pct` for a group's share of the whole. Use `declared_mix_pct` and `declared_area_pct` as group maps keyed by segment ID. Percent declarations use numbers from 0 to 100 with up to two decimals, such as `17.50`.
- Totals compare exactly. Share checks use two decimals with half-up rounding. A share check can stay pending while a needed amount or positive denominator is missing. Width uses the group total divided by the grand total, mix uses the cell divided by its group total, and area uses the cell divided by the grand total.

The Markdown report distinguishes missing data from explicit zero and compares any supplied declarations. Use `--format json` to pass the report to the chart brief skill. In JSON, amounts are integers scaled by `amount_scale`, which is 1,000,000. Ready indicates that the matrix is complete, group totals are positive, and supplied declarations match. Use the original source to review whether rows are additive and counted once. [Qlik Mekko chart](https://help.qlik.com/en-US/sense/May2026/Subsystems/Hub/Content/Sense_Hub/Visualizations/Mekko-Chart/mekko-chart.htm)
