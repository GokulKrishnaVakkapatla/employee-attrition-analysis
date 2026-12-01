# Employee Attrition Analysis and Retention Recommendations

A reproducible portfolio project combining PostgreSQL analysis, a scikit-learn classification pipeline, Matplotlib output, and a five-page Power BI implementation guide.

**Data integrity:** the included 1,470 employees are fictional, deterministic demo records. No original HR dataset was supplied. The requested 30.5% / 10.4%, 58.5%, ROC-AUC 0.80 and recall 64% are historical project-description claims, **not reproduced results of this implementation**. See `outputs/demo/results.json` for actual demo metrics. This reconstruction was implemented November 2026; it is not evidence of a completed October 2026 project.

![Synthetic overtime analysis](outputs/demo/overtime_attrition.png)

## Run in three commands

Python 3.10+:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .
attrition demo
```

The command writes fictional records, group summaries, JSON model evaluation, a PNG and `employees_powerbi.csv`. Results are reproducible for seed 42. To change it: `attrition demo --seed 7 --output outputs/seed7`.

### Bring an authorized source

```bash
attrition analyze --input /path/to/WA_Fn-UseC_-HR-Employee-Attrition.csv \
  --provenance 'User-provided IBM HR sample; source and usage terms reviewed' \
  --low-income 3000 --output outputs/real
```

The data contract accepts the IBM-style headers listed in `src/attrition/core.py`. Additional columns are ignored by modeling. EmployeeNumber must be unique; the target and overtime fields must use Yes/No. Features may contain missing values, which are imputed from training data only. Targets cannot be missing. The minimum supported analysis has 40 rows and at least five in each target class. Income threshold means strictly less than 3000 source units, not an inferred universal poverty/pay threshold.

## Analytical design

- Attrition rates use leavers divided by the number of employees in the displayed group. The income/overtime segment requires both MonthlyIncome < threshold and OverTime = Yes.
- A stratified 75/25 split precedes all learned preprocessing. Numeric medians/scaling and categorical mode/one-hot encoding fit only on training rows.
- Logistic regression uses `class_weight='balanced'`; a fixed 0.5 decision threshold is set before evaluating the holdout. No oversampling crosses the split, no threshold is tuned on test data, and EmployeeNumber and Attrition are excluded from predictors.
- ROC-AUC measures ranking; recall alone is insufficient, so precision, average precision, prevalence, accuracy and the confusion matrix are also exported. These are a single split estimate, not cross-validation confidence intervals or external validation.
- Analysis describes association, not evidence that overtime causes attrition. Synthetic signals validate the pipeline rather than an HR intervention.

## PostgreSQL

Requires Docker and Compose (or your own PostgreSQL 14+ instance):

```bash
docker compose up -d --wait
docker compose exec -T postgres psql -U analyst -d attrition -c "\copy employees FROM '/demo/employees_powerbi.csv' WITH (FORMAT csv, HEADER true)"
docker compose exec -T postgres psql -U analyst -d attrition < sql/03_analysis.sql
docker compose down
```

The schema initializes automatically on the fresh container. It persists in the container until removed; rerunning the import without clearing the table correctly fails on duplicate primary keys. PostgreSQL is bound to localhost with a clearly local demo password. For psql outside Docker, execute `01_schema.sql`, `02_load.sql`, then `03_analysis.sql` from the repository root. Never use demo credentials for production.

## Power BI handoff

See [five-page build guide](powerbi/BUILD_GUIDE.md), [DAX measures](powerbi/measures.dax), [Power Query](powerbi/employees.pq) and [theme](powerbi/theme.json). This repository delivers report source assets; a native PBIX has not been assembled or visually tested. The demo CLI itself runs without Power BI.

## Recommendations to evaluate

1. Review sustained overtime and staffing load, with employee feedback and workload measures.
2. Audit pay within comparable roles, experience and departments before prioritizing pay changes.
3. Pilot workload or compensation changes with an agreed comparison design and track retention alongside wellbeing and staffing costs.

Do not deploy this portfolio classifier for individual hiring, termination, pay or promotion decisions. A real implementation needs current permitted data, bias/error analysis, privacy safeguards and independent validation.

## Tests and automation

```bash
python -m unittest discover -s tests -v
# Optional if pytest is installed:
python -m pytest tests -q
```

GitHub Actions runs the tests and a full demo on Python 3.10 and 3.12. Tests cover schema failures, group denominators, deterministic generation, exclusion of target/IDs, holdout sizes, valid metrics and actual output generation. PostgreSQL execution and Power BI visual validation require their respective runtimes and are not represented as performed by Python tests.

## Layout

| Path | Contents |
|---|---|
| `src/attrition` | generator, contracts, summaries, model, command line |
| `sql` | PostgreSQL schema, import and analytical queries |
| `powerbi` | query, measures, theme and page-level build instructions |
| `outputs/demo` | committed reproducible fictional data and actual run output |
| `tests` | end-to-end and data-contract tests |

MIT applies to code. Fictional generated demo data is released under CC0-1.0; see `DATA_LICENSE.md`. Any external dataset retains its own terms.
