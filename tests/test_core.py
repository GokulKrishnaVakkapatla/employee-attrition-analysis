import unittest
import tempfile
from pathlib import Path
import pandas as pd
from attrition.core import generate_demo, validate, summarize, evaluate, run, FEATURES

class AttritionTests(unittest.TestCase):
    def test_deterministic_data(self):
        pd.testing.assert_frame_equal(generate_demo(),generate_demo())
        self.assertEqual(len(validate(generate_demo())),1470)
    def test_duplicate_ids_rejected(self):
        df=generate_demo(); df.loc[1,'EmployeeNumber']=1
        with self.assertRaises(ValueError): validate(df)
    def test_invalid_target_rejected(self):
        df=generate_demo(); df.loc[0,'Attrition']='Unknown'
        with self.assertRaises(ValueError): validate(df)
    def test_summary_matches_manual_count(self):
        df=generate_demo(); k,ot,_=summarize(df)
        self.assertEqual(k['leavers'],int(df.Attrition.eq('Yes').sum()))
        self.assertEqual(int(ot.Employees.sum()),len(df))
        self.assertAlmostEqual(float(ot.Leavers.sum()/ot.Employees.sum()),k['attrition_rate'])
    def test_no_target_or_id_in_features(self):
        self.assertNotIn('Attrition',FEATURES); self.assertNotIn('EmployeeNumber',FEATURES)
    def test_model_valid_metrics_and_split(self):
        m=evaluate(generate_demo())
        self.assertEqual(m['train_rows']+m['test_rows'],1470)
        self.assertGreater(m['roc_auc'],.5); self.assertLessEqual(m['recall'],1)
        self.assertEqual(sum(m['confusion_matrix_tn_fp_fn_tp']),m['test_rows'])
    def test_end_to_end_outputs(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'data.csv'; generate_demo().to_csv(path,index=False)
            result=run(path,Path(t)/'out','SYNTHETIC TEST')
            self.assertEqual(result['data_provenance'],'SYNTHETIC TEST')
            for file in ['results.json','employees_powerbi.csv','overtime_attrition.png']:
                self.assertTrue((Path(t)/'out'/file).exists())
    def test_extra_source_columns_do_not_change_export_contract(self):
        with tempfile.TemporaryDirectory() as t:
            df=generate_demo(); df['UnneededColumn']='ignored'
            path=Path(t)/'data.csv'; df.to_csv(path,index=False)
            run(path,Path(t)/'out','SYNTHETIC TEST')
            exported=pd.read_csv(Path(t)/'out'/'employees_powerbi.csv')
            self.assertEqual(len(exported.columns),13)
            self.assertNotIn('UnneededColumn',exported.columns)
            self.assertEqual(list(exported.columns[:3]),['EmployeeNumber','Age','Attrition'])
    def test_empty_segment_returns_null(self):
        k,_,_=summarize(generate_demo(),low_income=1)
        self.assertIsNone(k['low_income_overtime_attrition_rate'])

if __name__=='__main__': unittest.main()
