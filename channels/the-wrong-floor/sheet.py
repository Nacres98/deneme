"""python3 sheet.py out.jpg cols cell_w files... : contact sheet"""
import sys; from PIL import Image
o, c, w, *f = sys.argv[1:]; import os; f = [x for x in f if os.path.exists(x)]; c, w = int(c), int(w); I = [Image.open(x).convert("RGB") for x in f]; h = int(w * I[0].height / I[0].width); S = Image.new("RGB", (c * w, h * -(-len(I) // c)))
for i, m in enumerate(I): S.paste(m.resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
S.save(o, quality=90)
