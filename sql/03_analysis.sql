-- Overall attrition and overtime comparison. Rates are fractions, not percentages.
SELECT COUNT(*) AS employees, SUM("AttritionFlag") AS leavers,
       AVG("AttritionFlag") AS attrition_rate FROM employees;
SELECT "OverTime", COUNT(*) AS employees, SUM("AttritionFlag") AS leavers,
       ROUND(AVG("AttritionFlag"),4) AS attrition_rate
FROM employees GROUP BY "OverTime" ORDER BY "OverTime";

-- Configurable income band, deliberately explicit rather than claiming a causal effect.
WITH parameters AS (SELECT 3000::numeric AS income_threshold)
SELECT COUNT(*) AS employees, SUM("AttritionFlag") AS leavers,
       AVG("AttritionFlag") AS attrition_rate
FROM employees CROSS JOIN parameters
WHERE "MonthlyIncome" < income_threshold AND "OverTime" = 'Yes';

-- Department comparison. A small group should not drive policy alone.
SELECT "Department", COUNT(*) AS employees, AVG("AttritionFlag") AS attrition_rate,
       RANK() OVER (ORDER BY AVG("AttritionFlag") DESC) AS attrition_rank
FROM employees GROUP BY "Department" ORDER BY attrition_rank;

-- Salary/overtime matrix with denominators for dashboard heatmap.
SELECT CASE WHEN "MonthlyIncome" < 3000 THEN '<3000'
            WHEN "MonthlyIncome" < 6000 THEN '3000–5999' ELSE '6000+' END AS income_band,
       "OverTime", COUNT(*) AS employees, SUM("AttritionFlag") AS leavers,
       AVG("AttritionFlag") AS attrition_rate
FROM employees GROUP BY 1,2 ORDER BY 1,2;

-- Job satisfaction comparison, including group sizes.
SELECT "JobSatisfaction", COUNT(*) AS employees,
       AVG("AttritionFlag") AS attrition_rate
FROM employees GROUP BY 1 ORDER BY 1;
