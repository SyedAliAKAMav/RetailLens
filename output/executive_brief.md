# Online trading | Executive brief
**Synthetic demonstration · Week 30 Nov–6 Dec 2026 vs 23–29 Nov**

## Decision requested
Prioritise an app conversion investigation and restore availability of the two highest-impact products; commission a repeat-purchase diagnostic.

## Findings
- Gross online revenue fell from £17,214 to £9,143 (-46.9%); sessions 3,979 → 3,780; conversion 9.85% → 6.72%; AOV £43.91 → £36.00.
- Sequential revenue bridge: traffic £-861, conversion £-5,199, AOV £-2,011. Effects depend on allocation order and are not causal.
- App revenue fell £5,001; app conversion 11.51% → 6.47%. Check in-stock conversion and breakdown by acquisition source before suggesting a checkout fault. The model contains no checkout-step/error events.
- Stock-out model: 786/786 exposed sessions matched historical in-stock comparisons. Expected gross revenue £4,357, observed substitute revenue £853, estimated net gap £3,504. Wool jumper and cotton bedding are leading priorities. This is an estimate, not proven incremental sales loss. Do not add it to the revenue bridge.
- First-observed purchase cohorts: October M1 retention 27.1% vs September 33.9%. Investigate acquisition mix and first-purchase experience; the simulation's growing customer pool itself affects repeat rates.

## Recommendations and measurement
| Action | Proposed owner | Measure |
|---|---|---|
| Investigate app conversion by release, device, traffic source and in-stock product | Online product analytics | Conversion on comparable in-stock sessions; error and checkout-step rates when available |
| Restore availability of leading SKUs; test substitutes | Trading / merchandising | Availability, recovered revenue per exposed session, margin and substitution |
| Investigate first-to-second purchase; design a randomised holdout test | CRM / customer analytics | M1 repeat rate and incremental gross margin per eligible customer |

## Trust and limitations
98,855 sessions, 8,984 orders; 76.7% of orders linked to fictional customer IDs. Six automated data quality checks pass. Single focal product per session and single order line per order; gross sales exclude returns, discounts, delivery and margin. Anonymous orders are excluded from customer cohorts. December is incomplete and excluded from cohorts. Historical comparison can be confounded by seasonality, app changes and shifting customer mix. No causal claims, real M&S data or proprietary metrics.
