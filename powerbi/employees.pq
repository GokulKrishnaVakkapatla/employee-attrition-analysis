// Power BI Desktop: New Blank Query > Advanced Editor. Edit CsvPath before running.
let
    CsvPath = "C:\\projects\\employee-attrition-analysis\\outputs\\demo\\employees_powerbi.csv",
    Source = Csv.Document(File.Contents(CsvPath), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"EmployeeNumber", Int64.Type}, {"Age", Int64.Type}, {"Attrition", type text},
        {"OverTime", type text}, {"MonthlyIncome", type number}, {"YearsAtCompany", Int64.Type},
        {"JobSatisfaction", Int64.Type}, {"DistanceFromHome", Int64.Type},
        {"Department", type text}, {"JobRole", type text}, {"BusinessTravel", type text},
        {"AttritionFlag", Int64.Type}, {"LowIncome", type logical}
    }),
    IncomeBand = Table.AddColumn(Typed, "IncomeBand", each if [MonthlyIncome] = null then "Unknown" else if [MonthlyIncome] < 3000 then "<3000" else if [MonthlyIncome] < 6000 then "3000–5999" else "6000+", type text)
in
    IncomeBand
