# Build the five-page Power BI report

These are importable source assets and a tested CSV export, **not a built PBIX**. Power BI Desktop is required to assemble and visually verify the report. No screenshots or dashboard completion claims are fabricated.

1. Run the demo or analyze command, then open Power BI Desktop.
2. Choose Get Data → Blank Query, paste `employees.pq`, and update `CsvPath` to the absolute export path. Name the query **Employees**.
3. Import `theme.json` via View → Themes → Browse. Add the individual measures in `measures.dax`. Set Attrition Rate, Overtime Attrition, No Overtime Attrition and Low Income Overtime Attrition to percentage format (one decimal); format rate gaps in percentage points.
4. Use a 16:9 page, pale background, six aligned KPI cards across the top. Use synchronized Department, JobRole and OverTime slicers across pages. Clear slicers when validating totals against `results.json`.
5. Add a visible footer on every page: `Synthetic demonstration • fictional employees • associations do not establish causation`. Replace only after importing a documented source.

| Page | Six cards | Main visuals | Purpose |
|---|---|---|---|
| 1 Executive overview | Employees, Leavers, Retained, Attrition Rate, Average Income, Average Tenure | Attrition by Department bar; OverTime comparison; JobRole counts | Understand scope and denominators |
| 2 Overtime exposure | Employees, Overtime Employees, Overtime Attrition, No Overtime Attrition, Overtime Rate Gap, Leavers | OverTime × Department matrix with rate conditional formatting; subgroup count labels | Compare overtime groups within departments |
| 3 Compensation | Employees, Average Income, Attrition Rate, Low Income Overtime Employees, Low Income Overtime Attrition, Leavers | IncomeBand × OverTime heatmap; employee count by band; income distribution using explicit bins | Separate compensation associations from workload |
| 4 Employee experience | Employees, Attrition Rate, Average Tenure, Average Income, Leavers, Retained | JobSatisfaction rate bar; YearsAtCompany rate by bins; BusinessTravel comparison | Explore non-pay associations |
| 5 Retention actions and model | Employees, Leavers, Attrition Rate, Overtime Employees, Low Income Overtime Employees, Overtime Rate Gap | Action-priority table; imported model metrics from JSON or manual verified table; confusion matrix | Communicate cautious actions and evaluation limits |

## Actions table

Enter three records: review sustained overtime and staffing coverage; audit pay bands for comparable roles; survey workload and manager support. Include owner, measurable outcome, intervention date and review date. Do not claim estimated savings without an experiment or credible causal design.

## Model metrics

Use `results.json` as the source for holdout ROC-AUC, recall, precision, average precision, prevalence and confusion-matrix counts. Do not paste the originally requested 0.80 / 64% unless the actual run supports them. The model is not a decision engine; show aggregate diagnostics without publishing named employee scores.

## Validation checklist

- With no filters, cards equal the generated CSV row count and JSON counts.
- Heatmaps display employee counts as tooltips; mark cells with fewer than 20 employees as small samples.
- Blank segment rates remain blank rather than zero.
- Test synchronized slicers and report reset controls manually.
- Income is in source dataset units; no currency is asserted for synthetic data.
- Export the finished report as `employee_attrition.pbix` locally only after checking visuals; this repository does not include one.
