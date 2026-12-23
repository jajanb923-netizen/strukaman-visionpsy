#!/usr/bin/env python3
"""Generate synthetic fictional receipt images + ground truth (no real data)."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).parent
def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if Path(p).exists(): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

CASES = [
 dict(id="01-clean", shop="WARUNG BERKAH", note="clean printed receipt, total correct",
      items=[("Nasi Ayam",2,15000),("Es Teh",2,5000),("Kerupuk",1,3000)], printed=43000),
 dict(id="02-clean2", shop="TOKO MAKMUR", note="clean printed receipt, total correct",
      items=[("Beras 5kg",1,68000),("Minyak 1L",1,18500),("Gula 1kg",2,16000)], printed=118500),
 dict(id="03-mismatch", shop="WARUNG SARI", note="DIFFICULT: printed total is Rp5.000 too high",
      items=[("Mie Goreng",1,12000),("Kopi",1,8000),("Gorengan",4,2000)], printed=33000),
 dict(id="04-blurry", shop="WARUNG BERKAH", note="DIFFICULT: blurry photo, must not be trusted blindly",
      items=[("Soto Ayam",1,14000),("Es Jeruk",1,7000)], printed=21000, blur=3.2),
 dict(id="05-confusing", shop="TOKO JAYA", note="DIFFICULT: look-alike digits 1/7 and 0/8 in prices",
      items=[("Sabun",3,7000),("Sampo",1,18000),("Tisu",2,11000)], printed=61000),
 dict(id="07-rotated", shop="WARUNG MELATI", note="DIFFICULT: photo rotated 8 degrees, low contrast",
      items=[("Nasi Padang",1,20000),("Rendang",1,25000),("Es Teh",1,5000)], printed=50000, rotate=8),
 dict(id="06-no-total", shop="WARUNG LESTARI", note="DIFFICULT: receipt cropped, no printed total",
      items=[("Bakso",2,13000),("Es Teh",2,5000)], printed=None),
]

def render(c):
    lines = [c["shop"], "Jl. Contoh No. 1 (fiktif)", "-"*34]
    for name, qty, price in c["items"]:
        lines.append(f"{name:<16}{qty} x {price:>7,}".replace(",", "."))
        lines.append(f"{'':<24}{qty*price:>10,}".replace(",", "."))
    lines.append("-"*34)
    if c["printed"] is not None:
        lines.append(f"{'TOTAL':<24}{c['printed']:>10,}".replace(",", "."))
    lines.append("Terima kasih")
    im = Image.new("RGB", (640, 90 + 34*len(lines)), (250, 248, 240))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        d.text((36, 36 + 34*i), ln, fill=(20, 20, 20), font=font(24))
    if c.get("blur"): im = im.filter(ImageFilter.GaussianBlur(c["blur"]))
    if c.get("rotate"): im = im.rotate(c["rotate"], expand=True, fillcolor=(210,205,195))
    im.save(OUT / f"{c['id']}.png")

if __name__ == "__main__":
    truth = []
    for c in CASES:
        render(c)
        truth.append({**{k: c[k] for k in ("id", "shop", "note", "printed")},
                      "items": [{"name": n, "qty": q, "price": p} for n, q, p in c["items"]],
                      "true_sum": sum(q*p for _, q, p in c["items"])})
    (OUT / "ground_truth.json").write_text(json.dumps(truth, indent=2))
    print(f"{len(truth)} examples written")
