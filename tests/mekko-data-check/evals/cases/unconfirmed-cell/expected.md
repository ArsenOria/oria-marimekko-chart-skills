# Marimekko data check

**Hold** · 4 groups · 3 segments · 8 issues

- Dataset: Recreation class registrations
- Scope: October 2026 · registrations
- Source: Synthetic recreation registration ledger, October tab, rows 4–7
- Grand total: Missing

| Group | Adult | Youth | Family | Group total |
| --- | ---: | ---: | ---: | ---: |
| Arts | 30 | Missing | 0 | Missing |
| Fitness | 35 | 10 | 5 | 50 |
| Outdoors | 10 | 25 | 5 | 40 |
| Skills | 15 | 25 | 10 | 50 |
| Segment totals | 90 | Missing | 20 | Missing |

## Declared checks

| Field | Declared | Calculated | Status |
| --- | ---: | ---: | --- |
| Arts total | 60 | Pending | Pending |
| Arts width | 30.00% | Pending | Pending |
| Fitness total | 50 | 50 | Match |
| Fitness width | 25.00% | Pending | Pending |
| Fitness/adult within-group share | 70.00% | 70.00% | Match |
| Fitness/adult area share | 17.50% | Pending | Pending |
| Outdoors total | 40 | 40 | Match |
| Skills total | 50 | 50 | Match |
| Grand total | 200 | Pending | Pending |
| Adult segment total | 90 | 90 | Match |
| Youth segment total | 80 | Pending | Pending |
| Family segment total | 30 | 20 | Mismatch |

## Review

- Arts / Youth is missing. Supply a value or explicit zero.
- Arts total check: pending.
- Arts width check: pending.
- Fitness width check: pending.
- Fitness/adult area share check: pending.
- Grand total check: pending.
- Youth segment total check: pending.
- Family segment total check: mismatch.

Share checks use percentages rounded half-up to two decimals. Independently rounded shares can sum slightly above or below 100%.
