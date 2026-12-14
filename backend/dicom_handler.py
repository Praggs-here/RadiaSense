import io, numpy as np, pydicom
from PIL import Image
ALLOW = ["Modality", "StudyDescription", "SeriesDescription", "InstanceNumber", "Rows", "Columns", "PixelSpacing", "SliceThickness", "PhotometricInterpretation", "WindowCenter", "WindowWidth"]
def is_dicom(b, name=""): return b[128:132] == b"DICM" or name.lower().endswith((".dcm", ".dicom"))
def _first(v):
    try: return float(v[0]) if hasattr(v, "__iter__") and not isinstance(v, str) else float(v)
    except Exception: return None
def read_dicom(b):
    """Returns (PIL 8-bit image, safe metadata dict, sort key). Raises ValueError with a friendly message."""
    try: ds = pydicom.dcmread(io.BytesIO(b))
    except Exception as e: raise ValueError(f"Not a readable DICOM file: {e}")
    try: arr = ds.pixel_array
    except Exception as e: raise ValueError(f"Unsupported DICOM pixel data / transfer syntax ({ds.file_meta.TransferSyntaxUID.name if hasattr(ds,'file_meta') and 'TransferSyntaxUID' in ds.file_meta else 'unknown'}): {e}")
    if arr.ndim == 3 and int(getattr(ds, "SamplesPerPixel", 1)) == 1: arr = arr[0]
    if arr.ndim == 3:
        img = Image.fromarray(arr.astype(np.uint8)).convert("RGB")
    else:
        a = arr.astype(np.float64) * float(getattr(ds, "RescaleSlope", 1) or 1) + float(getattr(ds, "RescaleIntercept", 0) or 0)
        wc, ww = _first(getattr(ds, "WindowCenter", None)), _first(getattr(ds, "WindowWidth", None))
        lo, hi = (wc - ww / 2, wc + ww / 2) if wc is not None and ww else (a.min(), a.max())
        a = np.clip((a - lo) / max(hi - lo, 1e-9), 0, 1) * 255
        if str(getattr(ds, "PhotometricInterpretation", "")) == "MONOCHROME1": a = 255 - a
        img = Image.fromarray(a.astype(np.uint8), "L")
    meta = {}
    for k in ALLOW:
        if k in ds:
            v = ds.get(k); meta[k] = [float(x) for x in v] if k == "PixelSpacing" else str(v)
    pos = getattr(ds, "ImagePositionPatient", None)
    key = float(pos[2]) if pos is not None and len(pos) == 3 else float(getattr(ds, "InstanceNumber", 0) or 0)
    return img, meta, key
