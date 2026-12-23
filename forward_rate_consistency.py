"""Audit implied forward rates and reconstruct discount factors from consecutive curve nodes."""
import argparse
import json
import sys
from pathlib import Path
import math


def number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{name} must be numeric")
    try:
        result = float(value)
    except (ValueError, OverflowError):
        raise ValueError(f"{name} must be numeric") from None
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result

def run(data):
    raw=data['nodes']
    if not isinstance(raw,list) or len(raw)<2: raise ValueError('at least two nodes required')
    nodes=[]
    for node in raw:
        t=number(node['years'],'years'); df=number(node['discount_factor'],'discount_factor')
        if t<0 or df<=0 or (nodes and t<=nodes[-1][0]): raise ValueError('times must strictly increase, and discount factors positive')
        if t==0 and df!=1: raise ValueError('time-zero discount factor must equal one')
        nodes.append((t,df))
    convention=data.get('quote_convention','continuous')
    if convention not in ('continuous','simple','annual-effective'): raise ValueError('unsupported quote convention')
    tol=number(data.get('quote_tolerance_bp',1),'quote_tolerance_bp')
    if tol<0: raise ValueError('tolerance cannot be negative')
    observed=data.get('observed_forward_rates')
    if observed is not None and (not isinstance(observed,list) or len(observed)!=len(nodes)-1): raise ValueError('observed_forward_rates must have one quote per interval')
    result=[]; reconstructed=nodes[0][1]
    for i,((ta,dfa),(tb,dfb)) in enumerate(zip(nodes,nodes[1:])):
        term=tb-ta; log_growth=math.log(dfa)-math.log(dfb)
        cont=log_growth/term
        if convention=='continuous': implied=cont; log_reconstruct=implied*term
        elif convention=='simple': implied=math.expm1(log_growth)/term; log_reconstruct=math.log1p(implied*term)
        else: implied=math.expm1(cont); log_reconstruct=math.log1p(implied)*term
        reconstructed*=math.exp(-log_reconstruct)
        row=dict(start_year=ta,end_year=tb,continuous_forward_rate=cont,implied_quote=implied,reconstructed_discount_factor=reconstructed,discount_factor_residual=reconstructed-dfb)
        if observed is not None:
            quote=number(observed[i],'observed_forward_rate')
            if convention=='simple' and 1+quote*term<=0 or convention=='annual-effective' and 1+quote<=0: raise ValueError('observed quote outside convention domain')
            diff=(quote-implied)*10000
            row.update(observed_quote=quote,quote_difference_bp=diff,within_tolerance=abs(diff)<=tol)
        result.append(row)
    return dict(quote_convention=convention,intervals=result,mismatch_intervals=[i for i,row in enumerate(result) if row.get('within_tolerance') is False])

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='JSON file, or - for stdin')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == '-' else Path(args.input).read_text(encoding='utf-8')
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError('input must be a JSON object')
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
