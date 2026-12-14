import io, json, os, time, uuid
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from typing import List
from PIL import Image
import database as db, image_processing as ip, dicom_handler as dh, annotation_service as an, report_generator as rg, prediction_service as ps
from schemas import *
from database import rows, run, audit, now
app = FastAPI(title="RadiaSense API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
@app.on_event("startup")
def _s(): db.init()
@app.exception_handler(ValueError)
async def _ve(_, e): return JSONResponse(status_code=422, content={"error": str(e)})
def one(q, a, msg="Not found"):
    r = rows(q, a)
    if not r: raise HTTPException(404, msg)
    return r[0]
@app.get("/api/health")
def health():
    try: n = rows("SELECT COUNT(*) n FROM patients")[0]["n"]; dbs = "ok"
    except Exception: n, dbs = 0, "error"
    return dict(status="ok", database=dbs, patients=n, version="1.0.0", notice="Academic research prototype - not a clinical diagnostic tool", ai_model="Not connected")

@app.get("/api/patients")
def patients(q: str = ""):
    r = rows("SELECT p.*, (SELECT COUNT(*) FROM studies s WHERE s.patient_id=p.id) studies FROM patients p ORDER BY p.id")
    return [x for x in r if q.lower() in (x["pid"] + x["name"]).lower()]
@app.post("/api/patients", status_code=201)
def add_patient(b: PatientIn):
    n = rows("SELECT COALESCE(MAX(id),0)+1 n FROM patients")[0]["n"]; i = run("INSERT INTO patients(pid,name,age,gender,created_at) VALUES(?,?,?,?,?)", (f"SYN-{n:04d}", b.name + ("" if "fictional" in b.name.lower() else " (fictional)"), b.age, b.gender, now())); audit("patient_created", i)
    return one("SELECT * FROM patients WHERE id=?", (i,))
@app.get("/api/patients/{pid}")
def patient(pid: int):
    p = one("SELECT * FROM patients WHERE id=?", (pid,), "Patient not found"); p["studies"] = rows("SELECT * FROM studies WHERE patient_id=? ORDER BY study_date DESC", (pid,))
    p["reports"] = rows("SELECT r.id,r.status,r.updated_at,s.study_uid FROM reports r JOIN studies s ON s.id=r.study_id WHERE s.patient_id=?", (pid,)); return p
@app.put("/api/patients/{pid}")
def put_patient(pid: int, b: PatientIn):
    one("SELECT 1 FROM patients WHERE id=?", (pid,), "Patient not found"); run("UPDATE patients SET name=?,age=?,gender=? WHERE id=?", (b.name, b.age, b.gender, pid)); audit("patient_edited", pid); return patient(pid)
@app.delete("/api/patients/{pid}")
def del_patient(pid: int):
    one("SELECT 1 FROM patients WHERE id=?", (pid,), "Patient not found")
    for s in rows("SELECT id FROM studies WHERE patient_id=?", (pid,)): del_study(s["id"])
    run("DELETE FROM patients WHERE id=?", (pid,)); audit("patient_deleted", pid); return dict(deleted=pid)

SQ = "SELECT s.*, p.pid, p.name patient_name, p.age, p.gender, c.title case_title FROM studies s JOIN patients p ON p.id=s.patient_id LEFT JOIN cases c ON c.id=s.case_id"
@app.get("/api/studies")
def studies(modality: str = "", q: str = ""):
    r = rows(SQ + " ORDER BY s.study_date DESC, s.id DESC"); return [x for x in r if (not modality or x["modality"] == modality) and q.lower() in (x["study_uid"] + x["pid"] + x["patient_name"]).lower()]
@app.post("/api/studies", status_code=201)
def add_study(b: StudyIn):
    one("SELECT 1 FROM patients WHERE id=?", (b.patient_id,), "Patient not found")
    n = rows("SELECT COALESCE(MAX(id),0)+1 n FROM studies")[0]["n"]
    i = run("INSERT INTO studies(study_uid,patient_id,modality,region,study_date,department,priority,case_id,created_at) VALUES(?,?,?,?,?,?,?,?,?)", (f"STU-{n:05d}", b.patient_id, b.modality, b.region, b.study_date, b.department, b.priority, b.case_id, now())); audit("study_created", i); return study(i)
@app.get("/api/studies/{sid}")
def study(sid: int):
    s = one(SQ + " WHERE s.id=?", (sid,), "Study not found"); s["images"] = images_of(sid); s["case"] = one("SELECT * FROM cases WHERE id=?", (s["case_id"],)) if s["case_id"] else None
    s["history"] = rows("SELECT * FROM review_history WHERE study_id=? ORDER BY id DESC", (sid,)); return s
def images_of(sid):
    r = rows("SELECT id,study_id,original_name,kind,width,height,slice_number,meta,processing_ms FROM images WHERE study_id=? ORDER BY slice_number, id", (sid,))
    for x in r: x["meta"] = json.loads(x["meta"] or "{}")
    return r
@app.delete("/api/studies/{sid}")
def del_study(sid: int):
    one("SELECT 1 FROM studies WHERE id=?", (sid,), "Study not found")
    for im in rows("SELECT filename,preview FROM images WHERE study_id=? AND kind!='demo_illustration'", (sid,)):
        for f in {im["filename"], im["preview"]}:
            try: os.remove(os.path.join(db.UPLOADS, f))
            except OSError: pass
    for t in ("images", "annotations", "reports", "review_history"): run(f"DELETE FROM {t} WHERE study_id=?", (sid,))
    run("DELETE FROM studies WHERE id=?", (sid,)); audit("study_deleted", sid); return dict(deleted=sid)

@app.post("/api/images/upload", status_code=201)
async def upload(study_id: int = Form(...), files: List[UploadFile] = File(...)):
    one("SELECT 1 FROM studies WHERE id=?", (study_id,), "Study not found"); out = []
    for f in files:
        ext = os.path.splitext(f.filename or "")[1].lower()
        if ext not in ip.ALLOWED: raise HTTPException(422, f"Unsupported file type '{ext}'. Allowed: PNG, JPG, JPEG, DICOM")
        b = await f.read()
        if len(b) > ip.MAX_BYTES: raise HTTPException(413, "File exceeds 25 MB limit")
        if not b: raise HTTPException(422, "Empty file")
        t0 = time.time(); meta = {}; key = None; kind = "upload"
        try:
            if dh.is_dicom(b, f.filename or ""): img, meta, key = dh.read_dicom(b); kind = "dicom"
            else: img = ip.open_image(b)
        except ValueError as e: raise HTTPException(422, str(e))
        name = uuid.uuid4().hex; fn = name + (".dcm" if kind == "dicom" else ext); pv = name + "_preview.png"
        open(os.path.join(db.UPLOADS, fn), "wb").write(b)   # original is preserved untouched
        open(os.path.join(db.UPLOADS, pv), "wb").write(ip.to_png(img)); ms = round((time.time() - t0) * 1000, 1)
        n = rows("SELECT COUNT(*) n FROM images WHERE study_id=?", (study_id,))[0]["n"]
        i = run("INSERT INTO images(study_id,filename,preview,original_name,kind,width,height,slice_number,meta,processing_ms,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (study_id, fn, pv, os.path.basename(f.filename), kind, img.width, img.height, key if key is not None else n + 1, json.dumps(meta), ms, now())); audit("image_uploaded", i); out.append(i)
    return dict(image_ids=out, images=images_of(study_id))
@app.get("/api/images/{iid}")
def get_image(iid: int, variant: str = "preview"):
    im = one("SELECT * FROM images WHERE id=?", (iid,), "Image not found")
    fn = im["preview"] if variant == "preview" else im["filename"]
    return Response(open(os.path.join(db.UPLOADS, fn), "rb").read(), media_type="image/png" if fn.endswith(".png") else "application/octet-stream")
@app.post("/api/images/process")
def process(b: ProcessIn):
    im = one("SELECT * FROM images WHERE id=?", (b.image_id,), "Image not found")
    out = ip.process(Image.open(os.path.join(db.UPLOADS, im["preview"])), b.brightness, b.contrast, b.invert, b.rotate, b.flip, b.grayscale)
    return Response(ip.to_png(out), media_type="image/png", headers={"X-RadiaSense-Note": "processed preview; original unchanged"})
@app.get("/api/cases")
def cases(modality: str = ""): return [c for c in rows("SELECT * FROM cases") if not modality or c["modality"] == modality]
@app.get("/api/cases/{cid}")
def case(cid: int): return one("SELECT * FROM cases WHERE id=?", (cid,))

def ann_out(r):
    for x in r: x["data"] = json.loads(x["data"])
    return r
@app.post("/api/annotations", status_code=201)
def add_ann(b: AnnIn):
    im = one("SELECT width,height FROM images WHERE id=?", (b.image_id,), "Image not found"); d = b.data
    try:
        if b.kind == "box": assert d["w"] > 0 and d["h"] > 0 and 0 <= d["x"] <= im["width"] and 0 <= d["y"] <= im["height"]
        else: assert len(d["points"]) >= 3
    except (KeyError, AssertionError, TypeError): raise HTTPException(422, "Invalid annotation geometry")
    i = run("INSERT INTO annotations(study_id,image_id,kind,label,data,created_at) VALUES(?,?,?,?,?,?)", (b.study_id, b.image_id, b.kind, b.label, json.dumps(d), now())); audit("image_annotated", i)
    return ann_out(rows("SELECT * FROM annotations WHERE id=?", (i,)))[0]
@app.get("/api/annotations/{sid}")
def get_ann(sid: int): return ann_out(rows("SELECT * FROM annotations WHERE study_id=? ORDER BY id", (sid,)))
@app.put("/api/annotations/{aid}")
def put_ann(aid: int, b: AnnPut): one("SELECT 1 FROM annotations WHERE id=?", (aid,)); run("UPDATE annotations SET label=? WHERE id=?", (b.label, aid)); return ann_out(rows("SELECT * FROM annotations WHERE id=?", (aid,)))[0]
@app.delete("/api/annotations/{aid}")
def del_ann(aid: int): one("SELECT 1 FROM annotations WHERE id=?", (aid,)); run("DELETE FROM annotations WHERE id=?", (aid,)); return dict(deleted=aid)

def sync(sid, rstatus):
    upd = dict(submitted=("under_review",), approved=("completed",), rejected=("rejected",)).get(rstatus)
    run("UPDATE studies SET report_status=?" + (", review_status=?" if upd else "") + " WHERE id=?", (rstatus, *(upd or ()), sid))
@app.post("/api/reports", status_code=201)
def make_report(b: ReportCreate):
    s = study(b.study_id)
    if rows("SELECT 1 FROM reports WHERE study_id=? AND status!='rejected'", (b.study_id,)): raise HTTPException(409, "A report already exists for this study")
    anns = get_ann(b.study_id); c = s["case"]
    manual = ("Manually annotated regions (user-entered, not AI-detected): " + "; ".join(a["label"] for a in anns)) if anns else ""
    findings = (c["findings"] + ("\n\n" + manual if manual else "")) if c else (manual or "Findings to be entered manually by the reviewer.")
    i = run("INSERT INTO reports(study_id,indication,technique,findings,impression,comparison,status,source,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (b.study_id, "Educational demonstration case", f"{s['modality']} of the {s['region'].lower()} (technique as recorded in study metadata, if any)", findings, c["impression"] if c else "", "No comparison selected.", "draft",
             c["source"] if c else "Manual reviewer entry", now(), now())); sync(b.study_id, "draft"); audit("report_generated", i); return report(i)
@app.get("/api/reports")
def reports(): return rows("SELECT r.id,r.study_id,r.status,r.source,r.updated_at,s.study_uid,s.modality,p.pid FROM reports r JOIN studies s ON s.id=r.study_id JOIN patients p ON p.id=s.patient_id ORDER BY r.id DESC")
@app.get("/api/reports/{rid}")
def report(rid: int): return one("SELECT * FROM reports WHERE id=?", (rid,), "Report not found")
@app.put("/api/reports/{rid}")
def put_report(rid: int, b: ReportPut):
    r = report(rid); d = {k: v for k, v in b.model_dump().items() if v is not None}
    if d.get("status") in ("approved", "rejected") and not (d.get("reviewer") or r["reviewer"]): raise HTTPException(422, "Reviewer required to approve/reject")
    if d:
        run("UPDATE reports SET " + ",".join(f"{k}=?" for k in d) + ",updated_at=? WHERE id=?", (*d.values(), now(), rid))
        audit("report_reviewed" if "status" in d else "report_edited", rid)
        if "status" in d:
            sync(r["study_id"], d["status"]); run("INSERT INTO review_history(study_id,action,by,note,ts) VALUES(?,?,?,?,?)", (r["study_id"], d["status"], d.get("reviewer") or r["reviewer"], d.get("reviewer_notes", ""), now()))
    return report(rid)
def _ctx(rid):
    r = report(rid); s = one(SQ + " WHERE s.id=?", (r["study_id"],)); return r, s, dict(pid=s["pid"], name=s["patient_name"], age=s["age"], gender=s["gender"])
@app.get("/api/reports/{rid}/pdf")
def pdf(rid: int):
    r, s, p = _ctx(rid); imgs = []; im = rows("SELECT preview,id FROM images WHERE study_id=? ORDER BY slice_number LIMIT 1", (s["id"],))
    if im:
        b = open(os.path.join(db.UPLOADS, im[0]["preview"]), "rb").read(); imgs.append(("Selected image" + (" (schematic illustration)" if s["case_id"] else ""), b)); anns = get_ann(s["id"])
        if anns: imgs.append(("Annotated image (manual annotations)", an.render_annotated(b, anns)))
    audit("report_downloaded", rid); return Response(rg.pdf_report(r, s, p, imgs), media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=report_{rid}.pdf"})
@app.get("/api/reports/{rid}/text")
def txt(rid: int):
    r, s, p = _ctx(rid); audit("report_downloaded", rid); return Response(rg.text_report(r, s, p), media_type="text/plain", headers={"Content-Disposition": f"attachment; filename=report_{rid}.txt"})

@app.get("/api/reviews")
def reviews(): return rows(SQ + " ORDER BY CASE s.priority WHEN 'critical' THEN 0 WHEN 'urgent' THEN 1 ELSE 2 END, s.study_date")
@app.patch("/api/reviews/{sid}")
def patch_review(sid: int, b: ReviewPatch):
    s = one("SELECT * FROM studies WHERE id=?", (sid,), "Study not found"); rv = b.reviewer or s["reviewer"]
    if b.reviewer: run("UPDATE studies SET reviewer=? WHERE id=?", (b.reviewer, sid))
    if b.review_notes is not None: run("UPDATE studies SET review_notes=? WHERE id=?", (b.review_notes, sid))
    if b.action:
        if b.action in ("approve", "reject") and not rv: raise HTTPException(422, "Assign a reviewer first")
        st = dict(assign="pending", under_review="under_review", request_info="info_requested", approve="completed", reject="rejected", complete="completed")[b.action]
        if b.action != "assign": run("UPDATE studies SET review_status=? WHERE id=?", (st, sid))
        rep = rows("SELECT id FROM reports WHERE study_id=? ORDER BY id DESC LIMIT 1", (sid,))
        if rep and b.action in ("approve", "reject"): run("UPDATE reports SET status=?, reviewer=?, updated_at=? WHERE id=?", ("approved" if b.action == "approve" else "rejected", rv, now(), rep[0]["id"])); run("UPDATE studies SET report_status=? WHERE id=?", ("approved" if b.action == "approve" else "rejected", sid)); audit("report_reviewed", rep[0]["id"])
        run("INSERT INTO review_history(study_id,action,by,note,ts) VALUES(?,?,?,?,?)", (sid, b.action, rv, b.review_notes or "", now()))
    return study(sid)

def cnt(q, a=()): return rows(q, a)
@app.get("/api/analytics")
def analytics():
    return dict(modality=cnt("SELECT modality name, COUNT(*) value FROM studies GROUP BY modality"), review_status=cnt("SELECT review_status name, COUNT(*) value FROM studies GROUP BY review_status"),
        priority=cnt("SELECT priority name, COUNT(*) value FROM studies GROUP BY priority"), trend=cnt("SELECT strftime('%Y-%m-%d', study_date) d, COUNT(*) studies FROM studies GROUP BY d ORDER BY d"),
        cases=cnt("SELECT c.title name, COUNT(*) value FROM studies s JOIN cases c ON c.id=s.case_id GROUP BY c.id"), reviewer_workload=cnt("SELECT reviewer name, COUNT(*) value FROM studies WHERE reviewer IS NOT NULL GROUP BY reviewer"),
        uploads_per_day=cnt("SELECT substr(created_at,1,10) d, COUNT(*) uploads FROM images WHERE kind!='demo_illustration' GROUP BY d"))
@app.get("/api/dashboard")
def dashboard():
    n = lambda q: rows(q)[0]["n"]; lat = rows("SELECT AVG(processing_ms) a FROM images WHERE processing_ms IS NOT NULL")[0]["a"]
    done = n("SELECT COUNT(*) n FROM reports WHERE status='approved'"); tot = n("SELECT COUNT(*) n FROM reports")
    return dict(kpis=dict(studies=n("SELECT COUNT(*) n FROM studies"), xray=n("SELECT COUNT(*) n FROM studies WHERE modality='XR'"), mri=n("SELECT COUNT(*) n FROM studies WHERE modality='MRI'"),
        pending=n("SELECT COUNT(*) n FROM studies WHERE review_status IN ('pending','under_review','info_requested')"), completed=n("SELECT COUNT(*) n FROM studies WHERE review_status='completed'"),
        flagged_cases=n("SELECT COUNT(*) n FROM studies s JOIN cases c ON c.id=s.case_id WHERE c.key NOT LIKE 'normal%'"), reports=tot, completion_rate=round(done / tot, 3) if tot else None, avg_latency_ms=round(lat, 1) if lat else None),
        recent_studies=studies()[:8], recent_reports=reports()[:5], queue=[s for s in reviews() if s["review_status"] == "pending"][:6], analytics=analytics(), system=health())
@app.get("/api/models/status")
def models_status(): return ps.status()
@app.post("/api/models/predict")
def predict(b: PredictIn): return JSONResponse(status_code=503, content=ps.predict(b.modality, b.image_id))
@app.get("/api/audit-logs")
def logs(): return rows("SELECT * FROM audit_logs ORDER BY id DESC LIMIT 300")
DEFAULTS = dict(theme="dark", overlay_opacity=0.5, default_brightness=1.0)
@app.get("/api/settings")
def get_settings(): return {**DEFAULTS, **{r["key"]: json.loads(r["value"]) for r in rows("SELECT * FROM settings")}}
@app.put("/api/settings")
def put_settings(b: dict):
    for k, v in b.items():
        if k in DEFAULTS: run("INSERT OR REPLACE INTO settings VALUES(?,?)", (k, json.dumps(v)))
    return get_settings()
