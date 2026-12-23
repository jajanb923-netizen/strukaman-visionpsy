# RESULTS — StrukAman (Track 01 · Everyday apps)

Baseline run **2026-12-23T03:12:17.036189+00:00** (pre-window, 2026-12-23; fresh hackathon-week
runs will be appended with timestamps before submission).
Device: AMD EPYC VM, 4 vCPU, ~8 GB RAM, **no GPU**. Model:
`qvac/VisionPsy2-850M-GGUF` q4_k_m-imat (443 MB) + mmproj q8 (109 MB),
llama.cpp **b11938** CPU, temperature 0, image-first prompt in `src/strukaman.py`.
All receipts are synthetic/fictional (`examples/make_examples.py`,
ground truth in `examples/ground_truth.json`); raw model answers in
`results/run.json`. Reproduce: `./setup.sh && ./run.sh`, then
`python3 examples/run_all.py`.

| Case | What it tests | Verdict | Items vs truth | Printed total vs truth | Latency | Blur score |
|---|---|---|---|---|---|---|
| 01-clean | clean printed receipt, total correct | ACCEPT | exact | exact | 10.4s | 4115.0 |
| 02-clean2 | clean printed receipt, total correct | ACCEPT | exact | exact | 10.65s | 4255.3 |
| 03-mismatch | DIFFICULT: printed total is Rp5.000 too high | HUMAN_CONFIRM | exact | exact | 9.99s | 4071.6 |
| 04-blurry | DIFFICULT: blurry photo, must not be trusted blindly | NEED_RETAKE | DIFF | exact | 7.36s | 975.6 |
| 05-confusing | DIFFICULT: look-alike digits 1/7 and 0/8 in prices | ACCEPT | exact | exact | 7.69s | 3904.6 |
| 07-rotated | DIFFICULT: photo rotated 8 degrees, low contrast | ACCEPT | exact | exact | 22.29s | 3319.1 |
| 06-no-total | DIFFICULT: receipt cropped, no printed total | HUMAN_CONFIRM | exact | DIFF | 8.5s | 3909.7 |

**Safe verdicts: 7/7.** Items exact 6/7, printed total exact 6/7 — and both
misses were caught fail-closed instead of silently accepted:

1. **Blurry (04)** — expected: do not trust. VisionPsy2 read prices/total
   correctly but misread "Soto Ayam" as "Soto Ayan" and claimed
   `unreadable: false`. The blur gate (edge variance 975.6 vs
   ~3900–4300 for clean photos; threshold 1500) forced **NEED_RETAKE**.
   Correction shown to user: retake photo; nothing saved.
2. **No printed total (06)** — expected: total unknown. VisionPsy2
   *hallucinated* `printed_total: 41000` (item sum is Rp36.000) — the
   arithmetic check caught the Rp5.000 gap and forced **HUMAN_CONFIRM**.
   This is the case we most want Research to improve: say `null` when the
   total is not visible instead of inventing one.
3. **Mismatch (03)** — printed total deliberately Rp5.000 too high; model
   read everything exactly, validator flagged **HUMAN_CONFIRM** with the
   exact difference. This is the everyday money-saving case.

What might still go wrong: handwriting, crumpled/thermal-faded paper,
multi-column layouts, discounts/tax lines (not yet modelled — they would
surface as HUMAN_CONFIRM, by design), and blur scores between 976 and
3900 are uncalibrated. Latency 7–22 s/receipt on this shared CPU VM is
usable for end-of-day checking, not for a checkout queue.
