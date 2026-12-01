-- PostgreSQL 14+. Load the exported employees_powerbi.csv using 02_load.sql.
CREATE TABLE IF NOT EXISTS employees (
  "EmployeeNumber" integer PRIMARY KEY,
  "Age" integer CHECK ("Age" >= 18),
  "Attrition" text NOT NULL CHECK ("Attrition" IN ('Yes','No')),
  "OverTime" text NOT NULL CHECK ("OverTime" IN ('Yes','No')),
  "MonthlyIncome" numeric CHECK ("MonthlyIncome" >= 0),
  "YearsAtCompany" integer CHECK ("YearsAtCompany" >= 0),
  "JobSatisfaction" integer CHECK ("JobSatisfaction" BETWEEN 1 AND 4),
  "DistanceFromHome" integer CHECK ("DistanceFromHome" >= 0),
  "Department" text, "JobRole" text, "BusinessTravel" text,
  "AttritionFlag" integer CHECK ("AttritionFlag" IN (0,1)), "LowIncome" boolean,
  CHECK ("AttritionFlag" = CASE WHEN "Attrition" = 'Yes' THEN 1 ELSE 0 END)
);
