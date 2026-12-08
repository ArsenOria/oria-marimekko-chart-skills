import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
EXAMPLES = REPO / 'examples'
VALIDATOR = REPO / 'skills/mekko-data-check/scripts/validate_matrix.py'
BRIEF = REPO / 'skills/mekko-chart-brief/scripts/build_brief.py'


def import_script(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate = import_script('validate_matrix', VALIDATOR)
build = import_script('build_brief', BRIEF)


class MarimekkoTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((EXAMPLES / 'registrations.json').read_text(encoding='utf-8'))

    def test_examples_are_exact_and_composable(self):
        matrix = EXAMPLES / 'registrations.json'
        verified = EXAMPLES / 'validated-registrations.json'
        for script, args, expected in (
            (VALIDATOR, [matrix], 'data-check.md'),
            (VALIDATOR, [matrix, '--format', 'json'], 'validated-registrations.json'),
            (BRIEF, [verified], 'chart-brief.md'),
        ):
            with self.subTest(output=expected):
                actual = subprocess.check_output([sys.executable, '-B', str(script), *map(str, args)])
                self.assertEqual(actual, (EXAMPLES / expected).read_bytes())

    def test_exact_width_mix_and_area(self):
        result = validate.validate(self.data)
        self.assertEqual(result['grand_total'], 200_000_000)
        self.assertEqual(result['segment_totals'], {'adult':90_000_000,'youth':80_000_000,'family':30_000_000})
        self.assertEqual(len(result['checks']), 12)
        self.assertTrue(all(check['status'] == 'Match' for check in result['checks']))
        brief = build.brief(result)
        self.assertIn('| Arts | Youth | 20 | 30.00% | 33.33% | 10.00% |', brief)
        self.assertIn('| Fitness | Adult | 35 | 25.00% | 70.00% | 17.50% |', brief)
        self.assertIn('Adult in Fitness is the largest cell at 35 registrations.', brief)

    def test_precise_half_up_percentage_and_decimal_amounts(self):
        self.assertEqual(validate.percentage(1, 32), 313)
        self.assertEqual(build.percent(1, 32), '3.13%')
        self.assertEqual(validate.fixed('0.000001', 6, 'value'), 1)
        self.assertEqual(validate.fixed('0.100001', 6, 'value') + validate.fixed('0.2', 6, 'value'), 300001)
        self.assertEqual(build.amount(300001), '0.300001')

    def test_gap_is_distinct_from_zero_and_pending(self):
        self.data['groups'][0]['values']['youth'] = None
        self.data['groups'][0]['values']['family'] = 0
        result = validate.validate(self.data)
        self.assertEqual(result['status'], 'Hold')
        self.assertIsNone(result['grand_total'])
        self.assertIsNone(result['groups'][0]['values']['youth'])
        self.assertEqual(result['groups'][0]['values']['family'], 0)
        self.assertIn('| Arts | 30 | Missing | 0 | Missing |', validate.render(result))
        self.assertTrue(any(check['status'] == 'Pending' for check in result['checks']))
        with self.assertRaisesRegex(ValueError, 'Resolve the matrix issues'):
            build.brief(result)

    def test_zero_width_holds_chart(self):
        self.data['groups'][0]['values'] = {key:0 for key in ('adult','youth','family')}
        result = validate.validate(self.data)
        self.assertEqual(result['status'], 'Hold')
        self.assertEqual(result['groups'][0]['total'], 0)
        self.assertIn('Arts has zero total and needs positive width.', result['issues'])

    def test_declaration_mismatch_holds_chart(self):
        self.data['groups'][1]['declared_mix_pct']['adult'] = '17.50'
        self.data['groups'][1]['declared_area_pct']['adult'] = '70.00'
        result = validate.validate(self.data)
        self.assertEqual(result['status'], 'Hold')
        wrong = [check for check in result['checks'] if check['status'] == 'Mismatch']
        self.assertEqual([check['observed'] for check in wrong], ['70.00%', '17.50%'])

    def test_optional_declarations_absent(self):
        self.data.pop('declared_total')
        self.data.pop('declared_segment_totals')
        for group in self.data['groups']:
            for key in list(group):
                if key.startswith('declared_'):
                    del group[key]
        result = validate.validate(self.data)
        self.assertEqual(result['status'], 'Ready')
        self.assertIn('No declared totals or shares supplied.', validate.render(result))
        self.assertIn('17.50%', build.brief(result))

    def test_duplicate_ids_unknown_segments_and_mixed_units(self):
        duplicate = copy.deepcopy(self.data)
        duplicate['groups'][1]['id'] = 'arts'
        unknown = copy.deepcopy(self.data)
        unknown['groups'][0]['values']['other'] = 2
        mixed = copy.deepcopy(self.data)
        mixed['groups'][0]['unit'] = 'dollars'
        for bad, message in ((duplicate,'unique'),(unknown,'unknown segment'),(mixed,'match the matrix unit')):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                validate.validate(bad)

    def test_invalid_values_rejected(self):
        for value in (True, -1, 'NaN', 'Infinity', '0.0000001', '1e10000000000000000000000'):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'nonnegative plain decimal'):
                validate.fixed(value, 6, 'cell')

    def test_both_clis_reject_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / 'duplicate.json'
            data.write_text('{"value":1,"value":2}', encoding='utf-8')
            for script in (VALIDATOR, BRIEF):
                result = subprocess.run([sys.executable, '-B', str(script), str(data)],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertIn('Duplicate JSON key', result.stderr)

    def test_verified_totals_and_declared_checks_revalidated(self):
        verified = validate.validate(self.data)
        wrong_total = copy.deepcopy(verified)
        wrong_total['grand_total'] += 1
        wrong_check = copy.deepcopy(verified)
        wrong_check['checks'][0]['status'] = 'Mismatch'
        for report, message in ((wrong_total,'Grand total'),(wrong_check,'Declared checks')):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                build.brief(report)

    def test_tied_maximum_is_reported_with_measured_zero(self):
        path = REPO / 'tests/mekko-chart-brief/evals/cases/tied-largest-cells/validated-workshops.json'
        brief = build.brief(json.loads(path.read_text(encoding='utf-8')))
        self.assertIn('Morning in Garden, Evening in Music tie for the largest cell at 5 registrations each', brief)
        self.assertIn('| Garden | Evening | 0 | 41.67% | 0.00% | 0.00% |', brief)
        self.assertIn('Segment legend (top to bottom)', brief)


if __name__ == '__main__':
    unittest.main()
