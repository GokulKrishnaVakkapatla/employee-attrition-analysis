import argparse
import json
from pathlib import Path
from .core import generate_demo, run

def main():
    parser = argparse.ArgumentParser(description='Analyze employee attrition with explicit data provenance.')
    sub = parser.add_subparsers(dest='command', required=True)
    demo = sub.add_parser('demo',help='Create and analyze fictional records')
    demo.add_argument('--output',default='outputs/demo')
    demo.add_argument('--seed',type=int,default=42)
    analysis = sub.add_parser('analyze',help='Analyze a user-supplied IBM-style CSV')
    analysis.add_argument('--input',required=True)
    analysis.add_argument('--output',default='outputs/real')
    analysis.add_argument('--provenance',required=True,help='Describe source and permission/license')
    analysis.add_argument('--low-income',type=float,default=3000)
    args = parser.parse_args()
    if args.command == 'demo':
        out = Path(args.output); out.mkdir(parents=True,exist_ok=True)
        data = out/'synthetic_employees.csv'; generate_demo(seed=args.seed).to_csv(data,index=False)
        result = run(data,out,'SYNTHETIC DEMONSTRATION',seed=args.seed)
    else:
        if args.low_income <= 0: parser.error('--low-income must be positive')
        result = run(args.input,args.output,args.provenance,args.low_income)
    print(json.dumps(result,indent=2))

if __name__ == '__main__': main()
