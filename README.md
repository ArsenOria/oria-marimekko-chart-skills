<p align="center">
  <a href="https://www.oria.one/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wordmark-dark.svg">
      <img alt="Oria" src="assets/brand/wordmark-light.svg" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Oria - Marimekko Chart Claude Skills</h1>

<p align="center">Validate a Marimekko matrix and prepare a sourced chart brief with open-source Claude skills from <a href="https://www.oria.one/">Oria</a>.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-oria-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://www.oria.one/"><img alt="Oria" src="https://img.shields.io/badge/Oria-1e54cc"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <a href="https://agentskills.io/"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-6b7280"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-comparison.gif" width="1280" height="640" alt="Marimekko example with 200 synthetic recreation registrations. The illustrative chart brief shows four variable-width groups, and Adult Fitness is the largest rectangle at 35 registrations."></p>

| Capability | Without <a href="https://www.oria.one/">Oria</a> | With <a href="https://www.oria.one/">Oria</a> |
| --- | :---: | :---: |
| Validate matrix completeness, group totals and declared Marimekko shares | ✅ | ✅ |
| Prepare a sourced brief with widths, stack heights and area shares | ✅ | ✅ |
| Preview a designed deck through the Oria connector for Claude or ChatGPT | ❌ | ✅ |
| Export an editable PowerPoint file through the Oria connector | ❌ | ✅ |
| Redesign one slide at a time with the Oria desktop PowerPoint add-in | ❌ | ✅ |

Use the local skills to check matrix totals and prepare a sourced chart brief. Use the separately installed Oria connector to design slides from your reviewed material and export an editable PowerPoint file. [Connect Oria](https://www.oria.one/resources/install-oria-in-claude-and-chatgpt)

**Without the skill.** Sum each row and segment, divide group totals by the grand total, and calculate within-group shares and rectangle areas from the original values.

**Subscription.** The local scripts are free under MIT. Oria Starter is $19 a month with 60 tokens, Professional is $59 with 200 tokens, and Team is $399 with 1,200 shared tokens for up to 50 accounts. Prices exclude VAT. The 7-day Starter and Professional trial requires a payment method.

**Connected source.** The local skills read JSON and print a validation report or chart brief. Install the Oria connector or PowerPoint add-in separately for slide design.

## Overview

Two offline Claude skills help you review a Marimekko chart, also called a Mekko or variable-width stacked chart. Each includes a Python 3.9+ standard-library script, synthetic examples, and exact-output evals.

- [Marimekko data check](skills/mekko-data-check/SKILL.md) checks cell completeness, common units, group and segment totals, and supplied share declarations.
- [Marimekko chart brief](skills/mekko-chart-brief/SKILL.md) calculates group widths, within-group stack heights, and rectangle areas, then writes a chart title, legend, source, and takeaway.

A Marimekko chart shows the size of each group and the composition within it. [Qlik Mekko chart](https://help.qlik.com/en-US/sense/May2026/Subsystems/Hub/Content/Sense_Hub/Visualizations/Mekko-Chart/mekko-chart.htm) · [Tableau Marimekko chart introduction](https://www.tableau.com/blog/introduction-marimekko-chart-many-colors-and-many-names-58111)

## Quick start

### Validate a matrix and build the chart brief

Run these commands from the repository root with Python 3.9 or newer.

```sh
python3 skills/mekko-data-check/scripts/validate_matrix.py examples/registrations.json
python3 skills/mekko-data-check/scripts/validate_matrix.py examples/registrations.json --format json > checked-registrations.json
python3 skills/mekko-chart-brief/scripts/build_brief.py checked-registrations.json
```

The matrix is Ready with 200 registrations. Arts has the widest column at 30%. Adult Fitness is the largest cell at 35 registrations, 70% of Fitness and 17.50% of all registrations. [Matrix](examples/registrations.json) · [Data check](examples/data-check.md) · [Chart brief](examples/chart-brief.md) · [Synthetic source](examples/recreation-registration-ledger.md)

### Run the installed audit

After installing the plugin, open Claude Code with the [example inputs](examples/README.md) in the working folder.

> Use mekko-data-check on registrations.json. Show which totals and shares match.

> Use mekko-chart-brief on validated-registrations.json. Show the label and share specification.

Review the original registrations and the resulting brief before using them in a presentation. [Installed Claude Code run records](tests/README.md)

## Install

### Install from an extracted copy

Download or clone this repository. Add the extracted folder as a marketplace and install the plugin. The two example prompts were verified in Claude Code 2.1.316 using an isolated local plugin load.

```sh
claude plugin marketplace add "/absolute/path/to/extracted-repository"
claude plugin install oria-marimekko-chart@oria-marimekko-chart-skills
```

### Install from GitHub

Enter these commands at the Claude Code prompt to install both skills from this repository.

```text
/plugin marketplace add ArsenOria/oria-marimekko-chart-skills
/plugin install oria-marimekko-chart@oria-marimekko-chart-skills
```

**Portable skill package.** For a client that accepts individual skills, zip one folder under `skills/` with the repository's LICENSE and NOTICE. Keep each `SKILL.md`, `scripts/`, and `references/` together. The commands require Python 3.9 or newer.

<details>
<summary>Update the skills</summary>

Refresh the marketplace after downloading changes and rerun the quick start to check that the examples match the installed version.

```sh
claude plugin marketplace update oria-marimekko-chart-skills
```

</details>

## Skills

| Skill | Ask Claude | What you get |
| --- | --- | --- |
| [Marimekko data check](skills/mekko-data-check/SKILL.md) | Do the group totals and segment shares agree with these cells? | Markdown or JSON with totals, declaration results and issues. |
| [Marimekko chart brief](skills/mekko-chart-brief/SKILL.md) | Turn this Ready matrix into a labeled Marimekko chart brief. | Markdown with group widths, within-group heights, rectangle areas and a sourced takeaway. |

## What to export

| Task | Report or file |
| --- | --- |
| Audit the Marimekko inputs | [Local matrix with labels, values, unit, period and source (JSON)](examples/registrations.json) |
| Prepare the Marimekko chart brief | [Ready data-check output (JSON)](examples/validated-registrations.json) |

Keep one measure and period across every cell, and include a checkable source locator.

## On your own or with <a href="https://www.oria.one/">Oria</a>

**Local files.** Run both skills on your machine. Use the verified cell values to draw the geometry in your charting tool. Add the group labels, segment legend, period and source to the PowerPoint slide.

**Oria connector.** Install the official Oria connector in Claude or ChatGPT and share the relevant reviewed matrix and brief. Check the preview and request editable PowerPoint export. Inspect the exported chart geometry and labels before presenting. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

### Connect <a href="https://www.oria.one/">Oria</a>

1. Install the official connector for your chat client or install the PowerPoint add-in. [Claude](https://www.oria.one/docs/connect/claude) · [ChatGPT](https://www.oria.one/docs/connect/chatgpt) · [PowerPoint](https://www.oria.one/docs/connect/powerpoint)
2. Sign in with an eligible Oria account. Check the plan and token balance before requesting designs. [Billing and usage](https://www.oria.one/docs/billing/overview)
3. Share the relevant reviewed brief. Check the preview and request editable PowerPoint export through the connector.

## Trust

The bundled scripts read the named JSON files locally and make no network calls. The example is synthetic. Share material you are authorized to send when you use Oria’s hosted workflow. Oria says Starter may retain presentation content for history and reuse. It documents different retention terms for Professional, Team, and Enterprise. [Oria data storage](https://www.oria.one/docs/security/data-storage)

See the [security policy](.github/SECURITY.md).

## Limits

The validator checks the supplied matrix for consistency. Review the underlying source for the population, period, units, and any overlapping categories. The chart brief reports the geometry in Markdown, and its displayed percentages round half-up to two decimals. The preview shows an illustrative brief. [Matrix format](skills/mekko-data-check/references/matrix.md) · [Chart geometry](skills/mekko-chart-brief/references/chart-geometry.md)

The Oria PowerPoint web add-in inserts the selected design as a picture. Use a supported Microsoft 365 desktop version to work with editable elements in PowerPoint. The separately installed Claude and ChatGPT connectors can export an editable PowerPoint file. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

## FAQ

<details>
<summary>What does a Marimekko chart show?</summary>

Column widths represent group totals as a share of the grand total. Stack heights represent each segment as a share of its own group. Each rectangle’s area represents that segment and group cell as a share of the grand total. [Qlik Mekko chart](https://help.qlik.com/en-US/sense/May2026/Subsystems/Hub/Content/Sense_Hub/Visualizations/Mekko-Chart/mekko-chart.htm)

</details>

<details>
<summary>How do I calculate group width, segment height and rectangle area?</summary>

Divide the group total by the grand total for width, divide the cell by its group total for height, and divide the same cell by the grand total for area. In the example, the Fitness column is 25.00% of the chart width. The Adult segment takes 70.00% of that column’s height and 17.50% of the full chart area. [Chart brief](examples/chart-brief.md)

</details>

<details>
<summary>How should I handle missing values and zero cells?</summary>

Use null or omit the segment key for a missing cell. Enter an explicit zero for a measured zero. A zero cell has no area and remains in the table. The checker holds a matrix with missing cells or a zero-width group. [Matrix format](skills/mekko-data-check/references/matrix.md)

</details>

<details>
<summary>Why might the displayed percentages miss 100%?</summary>

The skills round each displayed percentage half-up to two decimals. Independently rounded shares can sum slightly above or below 100%. Use the exact cell values to draw the chart. [Chart geometry](skills/mekko-chart-brief/references/chart-geometry.md)

</details>

<details>
<summary>How can I use this brief in a PowerPoint slide?</summary>

Keep the verified amounts, legend order and source with the slide. Draw the chart in your charting tool or share the reviewed brief through Oria’s separately installed connector. Inspect the geometry and labels in the actual export. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

</details>

## Sponsor <a href="https://www.oria.one/">Oria</a>

Use or share the skills under MIT, or open an issue with synthetic inputs if you find a problem. For hosted slide design and PowerPoint export, see [Oria](https://www.oria.one/).

## Contributing

Include a small synthetic matrix or validation report and describe expected and observed behavior. Run the [offline tests](tests/README.md) before opening a pull request.

[Contribution guide](.github/CONTRIBUTING.md) · [Code of conduct](.github/CODE_OF_CONDUCT.md) · [Changelog](.github/CHANGELOG.md)

## Related <a href="https://www.oria.one/">Oria</a> repositories

- [Oria TAM SAM SOM Claude Skills](https://github.com/ArsenOria/oria-tam-sam-som-skills) — Check market sizing assumptions and prepare a sourced slide table.
- [Oria Consulting Slides Claude Skills](https://github.com/ArsenOria/oria-consulting-slides-skills) — Review the action title, layout and supporting evidence for your chart slide.

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for attribution and third-party notices.

---

<p align="center"><a href="https://www.oria.one/">Oria</a> · <a href="https://www.oria.one/docs">Help Center</a></p>
