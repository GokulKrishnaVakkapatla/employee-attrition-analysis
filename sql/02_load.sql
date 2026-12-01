-- psql only. Run from repository root after generating the demo.
\copy employees FROM 'outputs/demo/employees_powerbi.csv' WITH (FORMAT csv, HEADER true);
