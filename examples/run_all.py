#!/usr/bin/env python3
"""Run all synthetic cases against the local model; write results/run.json
with ground-truth comparison. Requires llama-server on :8080."""
import json, sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from strukaman import check
HERE = Path(__file__).parent
truth = {t["id"]: t for t in json.loads((HERE / "ground_truth.json").read_text())}
out = {"run_at_utc": datetime.now(timezone.utc).isoformat(), "cases": []}
for cid, t in truth.items():
    r = check(HERE / f"{cid}.png")
    r["case"] = cid; r["ground_truth"] = t
    r["items_exact"] = (
        [(i["name"], i["qty"], i["price"]) for i in r.get("items", [])] ==
        [(i["name"], i["qty"], i["price"]) for i in t["items"]])
    r["printed_exact"] = r.get("printed_total") == t["printed"]
    out["cases"].append(r)
    print(cid, r["verdict"], f"{r['latency_s']}s", "items_exact" if r["items_exact"] else "ITEMS-DIFF",
          "printed_exact" if r["printed_exact"] else "PRINTED-DIFF")
p = HERE.parent / "results" / "run.json"; p.parent.mkdir(exist_ok=True)
p.write_text(json.dumps(out, indent=2, ensure_ascii=False))
print("wrote", p)
