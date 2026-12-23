#!/usr/bin/env python3
"""StrukAman — local receipt checker powered by QVAC VisionPsy2-850M.

VisionPsy2 does ALL visual reading (items, prices, printed total) through a
local llama.cpp server. Deterministic code only validates arithmetic and
decides fail-closed: ACCEPT / HUMAN_CONFIRM / NEED_RETAKE. It never invents
a number the model did not return.
"""
import argparse, base64, io, json, re, sys, urllib.request
from pathlib import Path

PROMPT = """Read this Indonesian shop receipt photo carefully.
Return ONLY a JSON object, no markdown, in exactly this shape:
{"shop": "<shop name or null>", "items": [{"name": "<item>", "qty": <number>, "price": <unit price in rupiah as integer>}], "printed_total": <total printed on receipt in rupiah as integer, or null>, "unreadable": <true if any item or price cannot be read clearly, else false>}
Rules: copy numbers exactly as printed. If a value is blurry or missing, use null and set unreadable=true. Never guess or calculate the total yourself."""

def parse_idr(v):
    if v is None: return None
    if isinstance(v, (int, float)): return int(v)
    s = re.sub(r"[^0-9]", "", str(v))
    return int(s) if s else None

def extract_json(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m: return None
    try: return json.loads(m.group(0))
    except json.JSONDecodeError: return None

def blur_score(path):
    """Laplacian-variance proxy with Pillow only. Low = blurry."""
    try:
        from PIL import Image, ImageFilter
    except ImportError:
        return None
    im = Image.open(path).convert("L").resize((256, 256))
    px = list(im.filter(ImageFilter.FIND_EDGES).getdata())
    mean = sum(px) / len(px)
    return round(sum((p - mean) ** 2 for p in px) / len(px), 1)

def validate(data, blur=None, blur_threshold=1500.0):  # calibrated: clean ~3900-4300, blurry case 976:
    """Fail-closed verdict. Returns dict; never fabricates missing numbers."""
    if not data or not isinstance(data.get("items"), list) or not data["items"]:
        return {"verdict": "NEED_RETAKE", "reason": "model returned no readable items",
                "computed_total": None, "printed_total": None, "difference": None}
    items, bad = [], False
    for it in data["items"]:
        price, qty = parse_idr(it.get("price")), it.get("qty") or 1
        if price is None or not it.get("name"): bad = True
        items.append({"name": it.get("name"), "qty": qty, "price": price,
                      "line_total": price * qty if price is not None else None})
    printed = parse_idr(data.get("printed_total"))
    computed = sum(i["line_total"] for i in items if i["line_total"] is not None)
    diff = (printed - computed) if printed is not None else None
    if blur is not None and blur < blur_threshold:
        verdict, reason = "NEED_RETAKE", f"image too blurry (edge variance {blur} < {blur_threshold})"
    elif bad or data.get("unreadable") or printed is None:
        verdict, reason = "HUMAN_CONFIRM", "some values unreadable/missing; human must check the photo"
    elif diff != 0:
        verdict, reason = "HUMAN_CONFIRM", f"printed total differs from item sum by Rp{diff:,}"
    else:
        verdict, reason = "ACCEPT", "item sum matches printed total exactly"
    return {"verdict": verdict, "reason": reason, "shop": None if str(data.get("shop")).lower() in ("null","none","") else data.get("shop"),
            "items": items, "computed_total": computed,
            "printed_total": printed, "difference": diff, "blur_score": blur}

def ask_model(image_path, server="http://127.0.0.1:8080", timeout=600):
    b64 = base64.b64encode(Path(image_path).read_bytes()).decode()
    ext = Path(image_path).suffix.lower().lstrip(".") or "png"
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    body = {"messages": [{"role": "user", "content": [
        {"type": "image_url", "image_url": {"url": f"data:image/{mime};base64,{b64}"}},
        {"type": "text", "text": PROMPT}]}],
        "temperature": 0, "max_tokens": 512}
    req = urllib.request.Request(server + "/v1/chat/completions",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        resp = json.load(r)
    return resp["choices"][0]["message"]["content"]

def check(image_path, server="http://127.0.0.1:8080"):
    import time
    t0 = time.time()
    raw = ask_model(image_path, server)
    latency = round(time.time() - t0, 2)
    result = validate(extract_json(raw), blur=blur_score(image_path))
    result.update({"image": str(image_path), "model_raw": raw, "latency_s": latency,
                   "model": "qvac/VisionPsy2-850M-GGUF q4_k_m-imat + mmproj q8 (llama.cpp, local)"})
    return result

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("image")
    ap.add_argument("--server", default="http://127.0.0.1:8080")
    ap.add_argument("--out", help="also write JSON result to this path")
    a = ap.parse_args()
    r = check(a.image, a.server)
    print(json.dumps(r, indent=2, ensure_ascii=False))
    if a.out: Path(a.out).write_text(json.dumps(r, indent=2, ensure_ascii=False))
    return 0 if r["verdict"] == "ACCEPT" else 2

if __name__ == "__main__":
    sys.exit(main())
