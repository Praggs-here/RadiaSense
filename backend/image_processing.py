import io
from PIL import Image, ImageEnhance, ImageOps
ALLOWED = (".png", ".jpg", ".jpeg", ".dcm", ".dicom"); MAX_BYTES = 25 * 1024 * 1024
def open_image(b):
    try: img = Image.open(io.BytesIO(b)); img.load(); return img
    except Exception: raise ValueError("File is not a valid PNG/JPG image")
def process(img, brightness=1.0, contrast=1.0, invert=False, rotate=0, flip=False, grayscale=False):
    img = img.convert("RGB")
    if grayscale: img = ImageOps.grayscale(img).convert("RGB")
    img = ImageEnhance.Brightness(img).enhance(max(0.0, brightness)); img = ImageEnhance.Contrast(img).enhance(max(0.0, contrast))
    if invert: img = ImageOps.invert(img)
    if flip: img = ImageOps.mirror(img)
    if rotate % 360: img = img.rotate(-(rotate % 360), expand=True)
    return img
def to_png(img):
    buf = io.BytesIO(); img.convert("RGB" if img.mode not in ("L", "RGB") else img.mode).save(buf, "PNG"); return buf.getvalue()
