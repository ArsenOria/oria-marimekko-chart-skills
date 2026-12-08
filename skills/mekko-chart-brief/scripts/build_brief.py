"""Turn a ready Marimekko validation report into a chart brief."""

import argparse
import json
from pathlib import Path
import re
import sys


SCHEMA = 'mekko-validation-v1'
UNIT_SCALE = 1_000_000


def record(value, label):
    if not isinstance(value, dict):
        raise ValueError(f'{label} must be an object.')
    return value


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate JSON key: {key!r}.')
        result[key] = value
    return result


def line(value, label):
    if not isinstance(value, str) or not value.strip() or len(value.strip().splitlines()) != 1:
        raise ValueError(f'{label} must be nonempty single-line text.')
    return value.strip()


def integer(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f'{label} must be a nonnegative scaled integer.')
    return value


def read_entries(items, label):
    if not isinstance(items, list) or not items:
        raise ValueError(f'{label} must be a nonempty array.')
    by_id = {}
    names = set()
    for item in items:
        item = record(item, f'{label} entry')
        key = line(item.get('id'), f'{label} id')
        name = line(item.get('label'), f'{label} label')
        if key in by_id or name.casefold() in names:
            raise ValueError(f'{label} has a duplicate ID or label: {key!r}.')
        by_id[key] = item
        names.add(name.casefold())
    return by_id


def normalized(data):
    data = record(data, 'validation report')
    if data.get('schema') != SCHEMA or data.get('amount_scale') != UNIT_SCALE:
        raise ValueError('Run the Marimekko data check with --format json and supply that report.')
    if data.get('status') != 'Ready' or data.get('issues') != []:
        raise ValueError('Resolve the matrix issues and rerun the data check before building the chart brief.')
    checks = data.get('checks')
    if not isinstance(checks, list) or any(
        not isinstance(check, dict) or check.get('status') != 'Match'
        or not isinstance(check.get('declared'), str) or check.get('observed') != check['declared']
        for check in checks
    ):
        raise ValueError('Declared checks are inconsistent. Rerun the data check.')
    meta = {key: line(data.get(key), key) for key in ('title', 'period', 'unit', 'source')}
    segments = read_entries(data.get('segments'), 'segments')
    groups = []
    for group in read_entries(data.get('groups'), 'groups').values():
        name = group['label']
        values = record(group.get('values'), f'{name} values')
        if values.keys() != segments.keys():
            raise ValueError(f'{name} does not match the validated segment IDs.')
        cells = {key: integer(values[key], f'{name}/{key}') for key in segments}
        total = sum(cells.values())
        if total == 0 or total != integer(group.get('total'), f'{name} total'):
            raise ValueError(f'{name} has a zero or inconsistent total. Rerun the data check.')
        groups.append((name, cells, total))
    grand = sum(group[2] for group in groups)
    if grand != integer(data.get('grand_total'), 'grand total'):
        raise ValueError('Grand total is inconsistent. Rerun the data check.')
    segment_totals = {key: sum(cells[key] for _, cells, _ in groups) for key in segments}
    shown_totals = record(data.get('segment_totals'), 'segment totals')
    if shown_totals.keys() != segments.keys() or any(
        integer(shown_totals[key], f'{key} total') != total for key, total in segment_totals.items()
    ):
        raise ValueError('Segment totals are inconsistent. Rerun the data check.')
    return meta, segments, groups, grand


def amount(value):
    whole, fraction = divmod(value, UNIT_SCALE)
    return f'{whole}.{fraction:06d}'.rstrip('0').rstrip('.')


def percent(part, whole):
    hundredths, remainder = divmod(10_000 * part, whole)
    hundreds, decimals = divmod(hundredths + (2 * remainder >= whole), 100)
    return f'{hundreds}.{decimals:02d}%'


def md(value):
    return re.sub(r'([\\`*_{}\[\]<>|])', r'\\\1', value)


def brief(data):
    meta, segments, groups, grand = normalized(data)
    table = []
    leaders = []
    largest = max(value for _, cells, _ in groups for value in cells.values())
    for name, cells, total in groups:
        for key, value in cells.items():
            segment = segments[key]['label']
            table.append(f'| {md(name)} | {md(segment)} | {amount(value)} | {percent(total, grand)} | {percent(value, total)} | {percent(value, grand)} |')
            if value == largest:
                leaders.append((name, segment, total))

    if len(leaders) == 1:
        name, segment, total = leaders[0]
        takeaway = (f'{md(segment)} in {md(name)} is the largest cell at {amount(largest)} {md(meta["unit"])}. '
                    f'It accounts for {percent(largest, grand)} of all {md(meta["unit"])} '
                    f'and {percent(largest, total)} within {md(name)}.')
    else:
        tied = ', '.join(f'{md(segment)} in {md(name)}' for name, segment, _ in leaders)
        takeaway = f'{tied} tie for the largest cell at {amount(largest)} {md(meta["unit"])} each ({percent(largest, grand)} of the grand total per cell).'

    lines = [
        '# Marimekko chart brief', '',
        f"- Chart title: {md(meta['title'])} by group and segment",
        f"- Period: {md(meta['period'])}",
        f"- Measure: {md(meta['unit'])} · grand total {amount(grand)}",
        f"- Source locator: {md(meta['source'])}",
        '- Group order: ' + ', '.join(md(name) for name, _, _ in groups),
        '- Segment legend (top to bottom): ' + ', '.join(md(item['label']) for item in segments.values()),
        '', '## Takeaway', '', takeaway,
        '', '## Geometry and labels', '',
        '- Column width represents group total ÷ grand total.',
        '- Stack height represents cell value ÷ its group total.',
        '- Rectangle area represents cell value ÷ grand total.',
        '- Label columns with group names and use one legend color per segment. Include the measure, period and source below the chart.',
        '- Keep zero cells in the data table. They occupy no area.',
        '', '| Group | Segment | Value | Group width | Stack height | Rectangle area |',
        '| --- | --- | ---: | ---: | ---: | ---: |', *table, '',
        'Percentages round half-up to two decimal places. Draw with the original amounts to preserve the proportions.',
    ]
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('validation', type=Path)
    args = parser.parse_args()
    try:
        result = brief(json.loads(args.validation.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_object))
    except (OSError, ValueError, RecursionError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 2
    print(result)
    return 0


if __name__ == '__main__':
    sys.exit(main())
