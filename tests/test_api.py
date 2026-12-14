import sys, os, io; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import numpy as np, pydicom
from pydicom.dataset import FileDataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian, generate_uid
from PIL import Image
from fastapi.testclient import TestClient
import main
def png():
    b = io.BytesIO(); Image.fromarray((np.random.RandomState(0).rand(64, 64) * 255).astype("uint8")).save(b, "PNG"); return b.getvalue()
def dcm(inst, mono1=False):
    m = FileMetaDataset(); m.TransferSyntaxUID = ExplicitVRLittleEndian; m.MediaStorageSOPClassUID = "1.2.840.10008.5.1.4.1.1.4"; m.MediaStorageSOPInstanceUID = generate_uid()
    ds = FileDataset(None, {}, file_meta=m, preamble=b"\0" * 128); ds.is_little_endian = True; ds.is_implicit_VR = False
    ds.Modality = "MR"; ds.Rows = ds.Columns = 32; ds.BitsAllocated = 16; ds.BitsStored = 12; ds.HighBit = 11; ds.PixelRepresentation = 0; ds.SamplesPerPixel = 1
    ds.PhotometricInterpretation = "MONOCHROME1" if mono1 else "MONOCHROME2"; ds.InstanceNumber = inst; ds.PixelSpacing = [0.5, 0.5]; ds.PatientName = "SHOULD^NOTLEAK"
    ds.PixelData = (np.arange(1024, dtype=np.uint16).reshape(32, 32) * 3).tobytes(); b = io.BytesIO(); ds.save_as(b); return b.getvalue()
def test_all():
    with TestClient(main.app) as c:
        assert c.get("/api/health").json()["ai_model"] == "Not connected"
        assert len(c.get("/api/patients").json()) >= 30 and len(c.get("/api/cases").json()) == 13
        d = c.get("/api/dashboard").json(); assert d["kpis"]["studies"] >= 30 and d["kpis"]["xray"] + d["kpis"]["mri"] == d["kpis"]["studies"]
        p = c.post("/api/patients", json=dict(name="Test Person", age=40, gender="Female")).json(); assert "fictional" in p["name"]
        assert c.post("/api/patients", json=dict(name="", age=400, gender="x")).status_code == 422
        s = c.post("/api/studies", json=dict(patient_id=p["id"], modality="MRI", region="Brain", study_date="2026-12-01")).json()
        assert s["case"] is None
        r = c.post("/api/images/upload", data={"study_id": s["id"]}, files=[("files", ("b.dcm", dcm(2), "application/dicom")), ("files", ("a.dcm", dcm(1, True), "application/dicom"))]); assert r.status_code == 201
        ims = r.json()["images"]; assert [i["slice_number"] for i in ims] == [1.0, 2.0] and ims[0]["meta"]["PixelSpacing"] == [0.5, 0.5] and "PatientName" not in ims[0]["meta"]
        assert c.post("/api/images/upload", data={"study_id": s["id"]}, files=[("files", ("x.exe", b"hi", "a"))]).status_code == 422
        assert c.post("/api/images/upload", data={"study_id": s["id"]}, files=[("files", ("x.png", b"notanimage", "a"))]).status_code == 422
        i = c.post("/api/images/upload", data={"study_id": s["id"]}, files=[("files", ("x.png", png(), "image/png"))]).json()["image_ids"][0]
        pr = c.post("/api/images/process", json=dict(image_id=i, brightness=1.5, rotate=90, invert=True)); assert pr.status_code == 200 and Image.open(io.BytesIO(pr.content)).size == (64, 64)
        a = c.post("/api/annotations", json=dict(study_id=s["id"], image_id=i, kind="box", label="ROI", data=dict(x=5, y=5, w=20, h=20))).json(); assert a["source"] == "manual"
        assert c.post("/api/annotations", json=dict(study_id=s["id"], image_id=i, kind="polygon", label="bad", data=dict(points=[[1, 1]]))).status_code == 422
        assert c.put(f"/api/annotations/{a['id']}", json=dict(label="Edited")).json()["label"] == "Edited"
        rep = c.post("/api/reports", json=dict(study_id=s["id"])).json(); assert "Manually annotated" in rep["findings"]
        assert c.put(f"/api/reports/{rep['id']}", json=dict(status="approved")).status_code == 422
        assert c.put(f"/api/reports/{rep['id']}", json=dict(status="approved", reviewer="Dr. Reviewer A (demo)")).json()["status"] == "approved"
        assert c.get(f"/api/studies/{s['id']}").json()["review_status"] == "completed"
        pdf = c.get(f"/api/reports/{rep['id']}/pdf"); assert pdf.content[:4] == b"%PDF" and len(pdf.content) > 2000
        assert "research" in c.get(f"/api/reports/{rep['id']}/text").text.lower()
        cs = c.get("/api/studies/1").json(); assert cs["case"]["title"] == "Normal chest X-ray" and cs["images"][0]["kind"] == "demo_illustration"
        m = c.post("/api/models/predict", json=dict(modality="XR")); assert m.status_code == 503 and m.json()["status"] == "model_unavailable" and m.json()["result"] is None
        assert all(x["status"] == "Not connected" for x in c.get("/api/models/status").json()["models"])
        ev = [l["event"] for l in c.get("/api/audit-logs").json()]; assert {"image_uploaded", "image_annotated", "report_generated", "report_reviewed", "report_downloaded"} <= set(ev)
        assert c.patch("/api/reviews/1", json=dict(action="approve")).status_code in (200, 422)
        assert c.delete(f"/api/studies/{s['id']}").status_code == 200 and c.get(f"/api/studies/{s['id']}").status_code == 404
