import io, json
from PIL import Image, ImageDraw
def render_annotated(png_bytes, anns):
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB"); d = ImageDraw.Draw(img); w = max(2, img.height // 250)
    for a in anns:
        data = json.loads(a["data"]) if isinstance(a["data"], str) else a["data"]
        if a["kind"] == "box": d.rectangle([data["x"], data["y"], data["x"] + data["w"], data["y"] + data["h"]], outline=(6, 182, 212), width=w); pos = (data["x"] + 3, data["y"] + 3)
        else: pts = [tuple(p) for p in data["points"]]; d.line(pts + [pts[0]], fill=(6, 182, 212), width=w); pos = pts[0]
        d.text(pos, f'{a["label"]} (manual)', fill=(245, 158, 11))
    buf = io.BytesIO(); img.save(buf, "PNG"); return buf.getvalue()
