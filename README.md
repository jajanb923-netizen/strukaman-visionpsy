# StrukAman — VisionPsy2 receipt checker for small Indonesian shops

**Track 01 · Everyday apps** — VisionPsy Hackathon: Build Agents That See
(Tether QVAC, DoraHacks).

A warung owner photographs a supplier receipt. **QVAC VisionPsy2-850M,
running 100% locally** via llama.cpp, reads every item, quantity, price and
the printed total. Deterministic code then re-adds the items and fails
closed:

- **ACCEPT** — item sum matches the printed total exactly.
- **HUMAN_CONFIRM** — totals differ, a value is missing/unreadable: the app
  shows the exact difference and asks a human; it never invents a number.
- **NEED_RETAKE** — photo too blurry or nothing readable: ask for a new photo.

Who it helps: small-shop owners who currently re-check paper receipts by
hand and lose money to silent total errors. No cloud, no account, no data
leaves the device — receipts stay private.

## What VisionPsy2 does (and what it doesn't)

| Component | Role |
|---|---|
| `qvac/VisionPsy2-850M-GGUF` (`q4_k_m-imat` + `mmproj q8`) via llama.cpp | **All** visual reading: shop, items, qty, prices, printed total, unreadable flag |
| `src/strukaman.py` (stdlib + Pillow) | Arithmetic re-check, blur gate, fail-closed verdict. Sees no pixels beyond a blur score; fabricates nothing |
| `src/web.py` (stdlib) | Local upload UI showing raw model answer + verdict |

Prompt (image first, temperature 0): see `PROMPT` in `src/strukaman.py`.

## Reproduce (one path, CPU-only)

```bash
./setup.sh            # clones pinned llama.cpp b11938, builds CPU, downloads GGUF pair (~551 MB)
./run.sh              # starts llama-server on 127.0.0.1:8080 + web UI on 127.0.0.1:8090
python3 src/strukaman.py examples/01-clean.png     # CLI check, JSON verdict
python3 examples/run_all.py                        # all 6 cases -> results/run.json
python3 -m unittest discover -s tests              # validator tests, no model needed
```

Device used for RESULTS.md: AMD EPYC VM, 4 vCPU, ~8 GB RAM, no GPU.
Model: VisionPsy2-850M q4_k_m-imat (443 MB) + mmproj q8 (109 MB),
llama.cpp b11938 (the tag pinned by tether-ai-research/qvac-visionpsy2).

## Honest pre-work note

Scaffolding, synthetic examples and baseline runs were prepared on
2026-12-23, before the 11–17 Jan 2027 submission window. Fresh
hackathon-week verification runs (timestamped) will replace/augment
RESULTS.md before submission; nothing here claims otherwise.

## Reused

- VisionPsy2-850M GGUF + llama.cpp scripts: tether-ai-research/qvac-visionpsy2 (Apache-2.0)
- llama.cpp b11938 (MIT). All receipt images are synthetic and fictional.

Results: [RESULTS.md](RESULTS.md) · License: MIT
