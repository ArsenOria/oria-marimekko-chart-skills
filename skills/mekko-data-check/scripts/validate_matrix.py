"""Validate a common-unit Marimekko matrix and report exact stored amounts."""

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


def line(value, label):
    if not isinstance(value, str) or not value.strip() or len(value.strip().splitlines()) != 1:
        raise ValueError(f'{label} must be nonempty single-line text.')
    return value.strip()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate JSON key: {key!r}.')
        result[key] = value
    return result


def entries(raw, label):
    if not isinstance(raw, list) or not raw:
        raise ValueError(f'{label} must be a nonempty array.')
    seen_ids = set()
    seen_labels = set()
    parsed = []
    for item in raw:
        item = record(item, f'{label} entry')
        key = line(item.get('id'), f'{label} id')
        name = line(item.get('label'), f'{label} label')
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', key):
            raise ValueError(f'{label} id {key!r} must use letters, digits, hyphens or underscores.')
        if key in seen_ids or name.casefold() in seen_labels:
            raise ValueError(f'{label} IDs and labels must be unique. Check {key!r} ({name}).')
        seen_ids.add(key)
        seen_labels.add(name.casefold())
        parsed.append((key, name, item))
    return parsed


def fixed(value, places, label):
    spelling = str(value)
    pattern = rf'[0-9]{{1,18}}(?:\.[0-9]{{1,{places}}})?'
    if type(value) not in (int, str) or not re.fullmatch(pattern, spelling):
        raise ValueError(f'{label} must be a nonnegative plain decimal with at most {places} fractional digits.')
    whole, _, fractional = spelling.partition('.')
    return int(whole) * (10 ** places) + int(fractional.ljust(places, '0'))


def fixed_text(value, places):
    whole, fraction = divmod(value, 10 ** places)
    return f'{whole}.{fraction:0{places}d}'


def amount_text(value):
    return fixed_text(value, 6).rstrip('0').rstrip('.')


def percentage(part, whole):
    if whole is None or whole == 0 or part is None:
        return None
    hundredths, remainder = divmod(10_000 * part, whole)
    return hundredths + (2 * remainder >= whole)


def only_keys(value, allowed, label):
    mapping = record(value, label)
    unexpected = mapping.keys() - allowed
    if unexpected:
        raise ValueError(f'{label} has unknown segment IDs: {", ".join(sorted(unexpected))}.')
    return mapping


def normalize_groups(raw, segment_ids, meta):
    groups = []
    for key, name, item in entries(raw, 'groups'):
        for field in ('unit', 'period'):
            if field in item and line(item[field], f'{name} {field}') != meta[field]:
                raise ValueError(f'{name} {field} must match the matrix {field}.')
        values = only_keys(item.get('values'), segment_ids, f'{name} values')
        cells = {}
        for segment in segment_ids:
            value = values.get(segment)
            cells[segment] = None if value is None else fixed(value, 6, f'{name}/{segment}')
        present = [v for v in cells.values() if v is not None]
        total = sum(present) if len(present) == len(cells) else None
        groups.append({'id': key, 'label': name, 'values': cells, 'total': total, 'raw': item})
    return groups


def compare(checks, label, declared, observed, is_share=False):
    places = 2 if is_share else 6
    expected = fixed(declared, places, label)
    if is_share and expected > 10_000:
        raise ValueError(f'{label} must be between 0 and 100 percent.')
    form = (lambda value: fixed_text(value, 2) + '%') if is_share else amount_text
    status = 'Pending' if observed is None else ('Match' if observed == expected else 'Mismatch')
    checks.append({
        'field': label,
        'declared': form(expected),
        'observed': form(observed) if observed is not None else None,
        'status': status,
    })


def group_checks(checks, group, segment_ids, grand):
    name, raw = group['label'], group['raw']
    values, total = group['values'], group['total']
    if 'declared_total' in raw:
        compare(checks, f'{name} total', raw['declared_total'], total)
    if 'declared_width_pct' in raw:
        compare(checks, f'{name} width', raw['declared_width_pct'], percentage(total, grand), True)
    for field, role, denominator in (
        ('declared_mix_pct', 'within-group share', total),
        ('declared_area_pct', 'area share', grand),
    ):
        for segment, declared in only_keys(raw.get(field, {}), segment_ids, f'{name} {field}').items():
            compare(checks, f'{name}/{segment} {role}', declared,
                    percentage(values[segment], denominator), True)


def validate(data):
    data = record(data, 'matrix')
    meta = {field: line(data.get(field), field) for field in ('title', 'period', 'unit', 'source')}
    segments = [{'id': key, 'label': name} for key, name, _ in entries(data.get('segments'), 'segments')]
    segment_names = {item['id']: item['label'] for item in segments}
    groups = normalize_groups(data.get('groups'), segment_names, meta)
    complete = all(group['total'] is not None for group in groups)
    grand = sum(group['total'] for group in groups) if complete else None
    segment_totals = {}
    for segment in segment_names:
        values = [group['values'][segment] for group in groups]
        segment_totals[segment] = None if None in values else sum(values)

    issues = []
    checks = []
    for group in groups:
        for segment, value in group['values'].items():
            if value is None:
                issues.append(f"{group['label']} / {segment_names[segment]} is missing. Supply a value or explicit zero.")
        if group['total'] == 0:
            issues.append(f"{group['label']} has zero total and needs positive width.")
        group_checks(checks, group, segment_names, grand)
        del group['raw']
    if 'declared_total' in data:
        compare(checks, 'Grand total', data['declared_total'], grand)
    for segment, declared in only_keys(data.get('declared_segment_totals', {}), segment_names, 'declared_segment_totals').items():
        compare(checks, f'{segment_names[segment]} segment total', declared, segment_totals[segment])
    for check in checks:
        if check['status'] != 'Match':
            issues.append(f"{check['field']} check: {check['status'].lower()}.")

    return {
        'schema': SCHEMA,
        'amount_scale': UNIT_SCALE,
        'status': 'Hold' if issues else 'Ready',
        **meta,
        'segments': segments,
        'groups': groups,
        'grand_total': grand,
        'segment_totals': segment_totals,
        'checks': checks,
        'issues': issues,
    }


def md(value):
    return re.sub(r'([\\`*_{}\[\]<>|])', r'\\\1', value)


def display_amount(value):
    return 'Missing' if value is None else amount_text(value)


def render(result):
    segments = result['segments']
    groups = result['groups']
    checks = result['checks']
    lines = [
        '# Marimekko data check', '',
        f"**{result['status']}** · {len(groups)} groups · {len(segments)} segments · {len(result['issues'])} issues", '',
        f"- Dataset: {md(result['title'])}",
        f"- Scope: {md(result['period'])} · {md(result['unit'])}",
        f"- Source: {md(result['source'])}",
        f"- Grand total: {display_amount(result['grand_total'])}", '',
        '| Group | ' + ' | '.join(md(segment['label']) for segment in segments) + ' | Group total |',
        '| --- |' + ' ---: |' * (len(segments) + 1),
    ]
    for group in groups:
        row = [md(group['label']), *map(display_amount, group['values'].values()), display_amount(group['total'])]
        lines.append('| ' + ' | '.join(row) + ' |')
    totals = [display_amount(result['segment_totals'][segment['id']]) for segment in segments]
    lines.append('| Segment totals | ' + ' | '.join(totals) + f" | {display_amount(result['grand_total'])} |")

    lines.extend(('', '## Declared checks', ''))
    if checks:
        lines.extend(('| Field | Declared | Calculated | Status |', '| --- | ---: | ---: | --- |'))
        for check in checks:
            observed = check['observed'] if check['observed'] is not None else 'Pending'
            lines.append(f"| {md(check['field'])} | {check['declared']} | {observed} | {check['status']} |")
    else:
        lines.append('No declared totals or shares supplied. The matrix totals above were calculated from the cells.')
    lines.extend(('', '## Review', ''))
    lines.extend(f'- {md(issue)}' for issue in result['issues'])
    if result['status'] == 'Ready':
        lines.append('All cells are present, all group totals are positive, and all supplied declarations agree.')
    lines.extend(('', 'Share checks use percentages rounded half-up to two decimals. Independently rounded shares can sum slightly above or below 100%.'))
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('matrix', type=Path)
    parser.add_argument('--format', choices=('markdown', 'json'), default='markdown')
    args = parser.parse_args()
    try:
        data = json.loads(args.matrix.read_text(encoding='utf-8-sig'), parse_float=str, object_pairs_hook=unique_object)
        result = validate(data)
    except (OSError, ValueError, RecursionError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False) if args.format == 'json' else render(result))
    return 0


if __name__ == '__main__':
    sys.exit(main())
