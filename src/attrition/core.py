"""Data contracts, descriptive analysis, and holdout model evaluation."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (roc_auc_score, recall_score, precision_score, accuracy_score,
                             confusion_matrix, average_precision_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ['Age', 'MonthlyIncome', 'YearsAtCompany', 'JobSatisfaction', 'DistanceFromHome']
CATEGORICAL = ['OverTime', 'Department', 'JobRole', 'BusinessTravel']
FEATURES = NUMERIC + CATEGORICAL
REQUIRED = ['EmployeeNumber', 'Attrition'] + FEATURES

def generate_demo(rows=1470, seed=42):
    """Generate fictional HR data; not IBM data and not calibrated to résumé figures."""
    if rows < 50:
        raise ValueError('Use at least 50 records for a meaningful demo split.')
    rng = np.random.default_rng(seed)
    age = rng.integers(20, 61, rows)
    overtime = rng.choice(['Yes', 'No'], rows, p=[.29, .71])
    income = np.round(np.clip(rng.lognormal(8.4, .55, rows), 1200, 21000)).astype(int)
    years = np.minimum(rng.integers(0, 25, rows), age - 18)
    satisfaction = rng.integers(1, 5, rows)
    distance = rng.integers(1, 30, rows)
    logit = -2.0 + 1.0*(overtime == 'Yes') + .8*(income < 3000) - .3*(satisfaction-2) - .035*years + .02*distance
    target = rng.random(rows) < 1/(1+np.exp(-logit))
    return pd.DataFrame({'EmployeeNumber': np.arange(1, rows+1), 'Age': age,
        'Attrition': np.where(target, 'Yes', 'No'), 'OverTime': overtime,
        'MonthlyIncome': income, 'YearsAtCompany': years, 'JobSatisfaction': satisfaction,
        'DistanceFromHome': distance,
        'Department': rng.choice(['Sales','Research & Development','Human Resources'], rows),
        'JobRole': rng.choice(['Analyst','Manager','Specialist','Representative'], rows),
        'BusinessTravel': rng.choice(['Non-Travel','Travel_Rarely','Travel_Frequently'], rows)})

def validate(df):
    missing = set(REQUIRED)-set(df.columns)
    if missing:
        raise ValueError(f'Missing required columns: {sorted(missing)}')
    if df.EmployeeNumber.isna().any() or df.EmployeeNumber.duplicated().any():
        raise ValueError('EmployeeNumber must be unique and non-null.')
    if not df.Attrition.isin(['Yes','No']).all():
        raise ValueError('Attrition must contain only Yes or No with no nulls.')
    if not df.OverTime.isin(['Yes','No']).all():
        raise ValueError('OverTime must contain only Yes or No with no nulls.')
    for col in NUMERIC:
        if not pd.api.types.is_numeric_dtype(df[col]):
            raise ValueError(f'{col} must be numeric.')
        if np.isinf(df[col].dropna().to_numpy()).any() or (df[col].dropna() < 0).any():
            raise ValueError(f'{col} must contain finite nonnegative values.')
    if (df.Age.dropna() < 18).any() or not df.JobSatisfaction.dropna().isin([1,2,3,4]).all():
        raise ValueError('Age must be at least 18 and JobSatisfaction must be 1–4.')
    if len(df) < 40 or df.Attrition.value_counts().min() < 5 or df.Attrition.nunique() != 2:
        raise ValueError('Need >=40 records and >=5 observations in each target class.')
    return df

def summarize(df, low_income=3000):
    d = df.assign(AttritionFlag=df.Attrition.eq('Yes').astype(int))
    overtime = d.groupby('OverTime').AttritionFlag.agg(['count','sum','mean']).reset_index()
    overtime.columns = ['OverTime','Employees','Leavers','AttritionRate']
    department = d.groupby('Department').AttritionFlag.agg(['count','sum','mean']).reset_index()
    department.columns = ['Department','Employees','Leavers','AttritionRate']
    mask = (d.MonthlyIncome < low_income) & d.OverTime.eq('Yes')
    kpis = {'employees': len(d), 'leavers': int(d.AttritionFlag.sum()),
            'attrition_rate': float(d.AttritionFlag.mean()), 'low_income_threshold': low_income,
            'low_income_overtime_employees': int(mask.sum()),
            'low_income_overtime_attrition_rate': float(d.loc[mask,'AttritionFlag'].mean()) if mask.any() else None}
    return kpis, overtime, department

def evaluate(df, seed=42):
    """Split before preprocessing; fixed 0.5 threshold and untouched stratified holdout."""
    xtrain, xtest, ytrain, ytest = train_test_split(df[FEATURES], df.Attrition.eq('Yes').astype(int),
        test_size=.25, stratify=df.Attrition, random_state=seed)
    numeric = Pipeline([('impute', SimpleImputer(strategy='median')), ('scale', StandardScaler())])
    categorical = Pipeline([('impute', SimpleImputer(strategy='most_frequent')),
                           ('encode', OneHotEncoder(handle_unknown='ignore'))])
    prep = ColumnTransformer([('numeric', numeric, NUMERIC), ('categorical', categorical, CATEGORICAL)])
    model = Pipeline([('prepare', prep), ('model', LogisticRegression(class_weight='balanced', max_iter=2000, random_state=seed))])
    model.fit(xtrain, ytrain)
    prob = model.predict_proba(xtest)[:,1]
    pred = prob >= .5
    metrics = {'roc_auc': float(roc_auc_score(ytest, prob)),
        'average_precision': float(average_precision_score(ytest, prob)),
        'recall': float(recall_score(ytest,pred)), 'precision': float(precision_score(ytest,pred,zero_division=0)),
        'accuracy': float(accuracy_score(ytest,pred)), 'threshold': .5, 'seed': seed,
        'train_rows': len(xtrain), 'test_rows': len(xtest),
        'test_prevalence': float(ytest.mean()), 'confusion_matrix_tn_fp_fn_tp': confusion_matrix(ytest,pred).ravel().tolist()}
    return metrics

def run(input_path, output, provenance, low_income=3000, seed=42):
    if not np.isfinite(low_income) or low_income <= 0:
        raise ValueError('low_income must be finite and positive.')
    df = validate(pd.read_csv(input_path))
    out = Path(output); out.mkdir(parents=True, exist_ok=True)
    kpis, overtime, department = summarize(df, low_income)
    metrics = evaluate(df, seed)
    result = {'data_provenance': provenance, 'source_file': Path(input_path).name,
              'note': 'Associations are not causal effects. Model is a portfolio demonstration, not an employment decision system.',
              'kpis': kpis, 'model': metrics}
    (out/'results.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    overtime.to_csv(out/'overtime_summary.csv',index=False)
    department.to_csv(out/'department_summary.csv',index=False)
    export_columns = ['EmployeeNumber', 'Age', 'Attrition', 'OverTime', 'MonthlyIncome', 'YearsAtCompany', 'JobSatisfaction', 'DistanceFromHome', 'Department', 'JobRole', 'BusinessTravel']
    df[export_columns].assign(AttritionFlag=df.Attrition.eq('Yes').astype(int), LowIncome=df.MonthlyIncome.lt(low_income)).to_csv(out/'employees_powerbi.csv', index=False)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8,4.5))
    ax.bar(overtime.OverTime, overtime.AttritionRate*100, color=['#315b7c','#e79345'])
    ax.set(xlabel='Works overtime', ylabel='Attrition (%)', title=f'Attrition by overtime • {provenance}')
    for i,row in overtime.iterrows():
        ax.text(i,row.AttritionRate*100,f'{row.AttritionRate:.1%}\nn={int(row.Employees)}',ha='center', va='bottom')
    ax.set_ylim(0,max(overtime.AttritionRate*100)*1.3)
    fig.tight_layout(); fig.savefig(out/'overtime_attrition.png',dpi=160); plt.close(fig)
    plot = df.assign(IncomeBand=pd.cut(df.MonthlyIncome, [-1,2999,5999,float('inf')], labels=['<3000','3000–5999','6000+']), AttritionFlag=df.Attrition.eq('Yes').astype(int))
    heat = plot.pivot_table(index='IncomeBand', columns='OverTime', values='AttritionFlag', aggfunc='mean', observed=False)
    counts = plot.pivot_table(index='IncomeBand', columns='OverTime', values='AttritionFlag', aggfunc='count', observed=False)
    fig, ax = plt.subplots(figsize=(7,4.5))
    im = ax.imshow(heat.to_numpy(), cmap='YlOrRd', vmin=0, vmax=1)
    ax.set_xticks(range(len(heat.columns)), heat.columns)
    ax.set_yticks(range(len(heat.index)), heat.index)
    ax.set(xlabel='Works overtime', ylabel='Monthly income band', title=f'Income / overtime • {provenance}')
    for i in range(len(heat.index)):
        for j in range(len(heat.columns)):
            value = heat.iloc[i,j]
            ax.text(j,i, f'{value:.1%}\nn={int(counts.iloc[i,j])}' if pd.notna(value) else 'No records', ha='center', va='center')
    fig.colorbar(im,ax=ax,label='Attrition fraction'); fig.tight_layout()
    fig.savefig(out/'income_overtime_heatmap.png',dpi=160); plt.close(fig)
    return result
