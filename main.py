"""Calculate Spearman correlation with average ranks for ties."""
import argparse
from html import escape
import json
from pathlib import Path
from statistics import correlation


def ranks(values):
    positions = {}
    for i,v in enumerate(sorted(values),1):
        positions.setdefault(v,[]).append(i)
    lookup = {v:sum(p)/len(p) for v,p in positions.items()}
    return [lookup[v] for v in values]


def analyze(pairs):
    a,b = map(ranks,zip(*pairs))
    return dict(rho=correlation(a,b), first=a, second=b)


EXAMPLE = {'pairs': [[1, 9], [2, 4], [2, 4], [3, 1]]}


def report(data, result):
    """Build a self-contained report with bars scaled by absolute magnitude."""
    points = [(i+1, a-b) for i,(a,b) in enumerate(zip(result["first"],result["second"]))]
    peak = max((abs(y) for _,y in points), default=0) or 1
    bars = []
    for label, value in points:
        width = 100*abs(value)/peak
        color = "#ffac81" if value < 0 else "#62e2c8"
        bars.append(f'<div><span>{escape(str(label))}</span><b>{value}</b></div>'
                    f'<aside><i style="background:{color};width:{width:.4f}%"></i></aside>')
    raw = escape(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>RankBridge report</title><style>
body{font:16px/1.5 system-ui;background:#101723;color:#edf3ff;max-width:780px;margin:5vw auto;padding:20px}
h1{font-size:clamp(32px,7vw,56px);letter-spacing:-.05em;margin:0}
small,b{color:#62e2c8}div{display:flex;gap:18px;justify-content:space-between}
aside,i{height:10px;display:block;border-radius:6px}aside{background:#273749;margin:6px 0 18px}
pre{padding:18px;background:#182435;white-space:pre-wrap}body{overflow-wrap:anywhere}
summary{cursor:pointer}details{margin-top:32px}</style>
<small>PYTHON / DATA ANALYSIS</small><h1>RankBridge</h1>
<p>Rank difference by observation (first minus second)</p>""" + "".join(bars) + (
        "<details open><summary>Full results</summary><pre>" + raw + "</pre></details></html>")


def self_test():
    output = analyze(**EXAMPLE)
    if not (abs(output["rho"]+1) < 1e-9):
        raise AssertionError(output)
    if not (abs(analyze([[1,1],[2,2],[3,3]])["rho"]-1)<1e-9):
        raise AssertionError("Boundary case failed")
    if "<title>RankBridge report</title>" not in report(EXAMPLE, output):
        raise AssertionError("Report failed")
    print("Reference, boundary and report checks passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, help="Input JSON file")
    parser.add_argument("--test", action="store_true", help="Check reference case")
    parser.add_argument("--example", action="store_true", help="Print example input")
    parser.add_argument("--report", type=Path, help="Create a new offline HTML report")
    args = parser.parse_args()
    if args.report and (args.example or args.test):
        parser.error("Use --report separately from --example and --test")
    if args.test:
        return self_test()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8")) if args.file else EXAMPLE
        value = data if args.example else analyze(**data)
        if args.report:
            html = report(data, value)
            with args.report.open("x", encoding="utf-8") as stream:
                stream.write(html)
        print(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False))
    except (ValueError, TypeError, KeyError, IndexError, ArithmeticError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
