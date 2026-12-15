"""Read-only Chutes SN64 model-catalog contract checks."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal
import html
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen

URL = "https://llm.chutes.ai/v1/models"
LIMIT = 2 * 1024 * 1024
WATCH = ("context_length", "input_modalities", "output_modalities", "supported_features", "pricing")

def numeric(value):
    return type(value) in (int, float) and Decimal(str(value)).is_finite() and value >= 0

def normalize(payload):
    rows = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected non-empty data array")
    result, errors = {}, []
    for n, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"row {n}: not an object")
            continue
        model = row.get("id")
        if not isinstance(model, str) or not model.strip() or model in result:
            errors.append(f"row {n}: missing or duplicate model ID")
            continue
        result[model] = {k: row[k] for k in WATCH if k in row}
        ctx = row.get("context_length")
        if type(ctx) is not int or ctx < 1:
            errors.append(f"{model}: invalid context_length")
        for field in ("input_modalities", "output_modalities", "supported_features"):
            vals = row.get(field)
            if field == "supported_features" and vals is None:
                continue
            if not isinstance(vals, list) or any(not isinstance(v, str) for v in vals):
                errors.append(f"{model}: malformed {field}")
            else:
                result[model][field] = sorted(set(vals))
        price = row.get("pricing")
        if not isinstance(price, dict) or not all(numeric(price.get(k)) for k in ("prompt", "completion")):
            errors.append(f"{model}: missing or invalid token prices")
    return result, errors

def compare(before, after):
    return {
        "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()),
        "changed": {m: {k: {"before": before[m].get(k), "after": after[m].get(k)}
            for k in WATCH if before[m].get(k) != after[m].get(k)}
            for m in sorted(before.keys() & after.keys()) if before[m] != after[m]},
    }

def matches(models, policy):
    options = []
    for model, meta in models.items():
        if policy.get("models") and model not in policy["models"]:
            continue
        ctx = meta.get("context_length")
        if type(ctx) is not int or ctx < policy.get("min_context", 1):
            continue
        capabilities = [("input", "input_modalities"), ("output", "output_modalities"), ("features", "supported_features")]
        if any(not isinstance(meta.get(key, []), list) or not set(policy.get(p, [])).issubset({v for v in meta.get(key, []) if isinstance(v, str)}) for p,key in capabilities):
            continue
        price = meta.get("pricing")
        if not isinstance(price, dict) or not all(numeric(price.get(k)) for k in ("prompt", "completion")):
            continue
        cost = sum(Decimal(str(price[k])) * Decimal(policy.get(p, 0)) / 1_000_000 for k,p in [("prompt","input_tokens"),("completion","output_tokens")])
        if "max_usd" not in policy or cost <= Decimal(str(policy["max_usd"])):
            options.append({"model": model, "estimated_usd": float(cost), "context_length": ctx})
    return sorted(options, key=lambda x: (x["estimated_usd"],x["model"]))

def fetch():
    start = time.monotonic()
    with urlopen(Request(URL, headers={"Accept":"application/json","User-Agent":"SubnetContractCheck/0.1"}), timeout=12) as res:
        data = res.read(LIMIT+1)
        if len(data) > LIMIT:
            raise ValueError("model catalog exceeds size limit")
        stats = {"http": res.status, "elapsed_ms": round((time.monotonic()-start)*1000), "bytes": len(data)}
    return json.loads(data), stats

def html_report(report):
    esc = lambda s: html.escape(str(s))
    state = "PASS" if report["pass"] else "FAIL"
    rows = "".join(f"<tr><td>{esc(x['model'])}</td><td>{x['context_length']:,}</td><td>${x['estimated_usd']:.6f}</td></tr>" for x in report["matches"][:12])
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Subnet Contract Check</title>
<style>body{{margin:0;background:#101721;color:#edf3ff;font:16px system-ui}}main{{max-width:900px;margin:auto;padding:5vw}}h1{{font-size:clamp(2rem,6vw,4rem);line-height:1.04;margin:16px 0}}small,p{{color:#9baec8;line-height:1.5}}.pill{{color:#96ebcd;letter-spacing:.1em}}table,pre{{background:#182433;border-radius:12px;width:100%;padding:12px}}th,td{{padding:8px;text-align:left}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}a{{color:#96ebcd}}</style><main>
<div class="pill">BITTENSOR / SN64 · {state}</div><h1>Subnet Contract Check</h1><p>{esc(report['source'])} · {esc(report['time_utc'])} · {report['model_count']} models · {len(report['matches'])} match policy</p>
<h2>Eligible routes</h2><table><thead><tr><th>Model</th><th>Context</th><th>Estimate / request</th></tr></thead><tbody>{rows}</tbody></table>
<p>Estimates use advertised prices for the configured token counts. Catalog reachability is not inference health. No inference requests, keys or payments are used.</p>
<h2>Evidence</h2><pre>{esc(json.dumps({k:v for k,v in report.items() if k != 'matches'},indent=2))}</pre></main></html>"""

def read_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", default="policy.json")
    parser.add_argument("--input", help="offline capture, export format or raw catalog")
    parser.add_argument("--baseline", help="compare against a previously saved catalog")
    parser.add_argument("--capture", help="write raw catalog and transport evidence here")
    parser.add_argument("--json", dest="json_out")
    parser.add_argument("--html", dest="html_out")
    args = parser.parse_args()
    clock = datetime.now(timezone.utc).isoformat(timespec="seconds")
    report = {"time_utc":clock,"source":"offline replay" if args.input else URL,"model_count":0,"matches":[],"errors":[]}
    def raw(c): return c.get("catalog", c) if isinstance(c, dict) else c
    try:
        pol = read_json(args.policy)
        if args.input:
            payload = raw(read_json(args.input))
            transport = None
        else:
            payload, transport = fetch()
        if args.capture:
            Path(args.capture).write_text(json.dumps({"captured_at":clock,"transport":transport,"catalog":payload},indent=2)+"\n")
        report["transport"] = transport
        models, errors = normalize(payload)
        report.update(model_count=len(models), errors=errors, matches=matches(models,pol))
        if args.baseline:
            old, old_errors = normalize(raw(read_json(args.baseline)))
            if old_errors:
                raise ValueError("baseline contains invalid contracts")
            report["drift"] = compare(old,models)
        if not report["matches"]:
            report["errors"].append("no advertised model meets client policy")
    except (OSError, ValueError, TypeError, ArithmeticError) as exc:
        report["errors"].append(str(exc))
    report["pass"] = not report["errors"]
    result = json.dumps(report,indent=2)+"\n"
    if args.json_out: Path(args.json_out).write_text(result)
    if args.html_out: Path(args.html_out).write_text(html_report(report))
    print(result,end="")
    return 0 if report["pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
