import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle
DISC = "RadiaSense is an academic research prototype. This is an educational/research document using synthetic patient data. It is not a clinical diagnostic report and has no clinical validation or regulatory approval."
def text_report(r, s, p):
    return "\n".join(["RADIASENSE - EDUCATIONAL / RESEARCH REPORT", f"Patient (synthetic): {p['pid']} {p['name']}, {p['age']}y {p['gender']}", f"Study: {s['study_uid']} | {s['modality']} {s['region']} | {s['study_date']}",
        f"Status: {r['status']} | Reviewer: {r['reviewer'] or '-'}", f"Findings source: {r['source']}", "", "CLINICAL INDICATION", r["indication"], "", "TECHNIQUE", r["technique"], "", "FINDINGS", r["findings"], "", "IMPRESSION", r["impression"], "",
        "COMPARISON", r["comparison"], "", "REVIEWER NOTES", r["reviewer_notes"], "", f"Generated: {r['updated_at']}", DISC])
def pdf_report(r, s, p, images):
    buf = io.BytesIO(); doc = SimpleDocTemplate(buf, pagesize=A4, title="RadiaSense Report"); st = getSampleStyleSheet(); el = []
    el += [Paragraph("<b>RadiaSense</b> - Educational Imaging Report", st["Title"]), Paragraph("ACADEMIC RESEARCH PROTOTYPE - NOT A CLINICAL DOCUMENT", st["Normal"]), Spacer(1, 8)]
    t = Table([["Patient ID (synthetic)", p["pid"]], ["Name (fictional)", p["name"]], ["Age / Gender", f"{p['age']} / {p['gender']}"], ["Study", s["study_uid"]], ["Modality / Region", f"{s['modality']} / {s['region']}"], ["Study date", s["study_date"]],
               ["Report status", r["status"]], ["Reviewer", r["reviewer"] or "-"], ["Report timestamp", r["updated_at"]]], colWidths=[130, 330])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("BACKGROUND", (0, 0), (0, -1), colors.whitesmoke)])); el += [t, Spacer(1, 10)]
    for cap, b in images:
        try:
            from PIL import Image; im = Image.open(io.BytesIO(b)); w = 230; h = w * im.height / im.width
            el += [Paragraph(cap, st["Italic"]), RLImage(io.BytesIO(b), width=w, height=min(h, 260))]
        except Exception: pass
    for h, k in [("Clinical indication", "indication"), ("Technique", "technique"), ("Findings (source: " + str(r["source"]) + ")", "findings"), ("Impression", "impression"), ("Comparison", "comparison"), ("Reviewer notes", "reviewer_notes")]:
        el += [Spacer(1, 6), Paragraph(f"<b>{h}</b>", st["Heading4"]), Paragraph((r[k] or "-").replace("\n", "<br/>"), st["Normal"])]
    el += [Spacer(1, 14), Paragraph(f"<font size=8>{DISC}</font>", st["Normal"])]; doc.build(el); return buf.getvalue()
