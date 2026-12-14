import random, os, json, shutil, datetime as dt
from PIL import Image, ImageDraw
from database import conn, UPLOADS, now
SRC = "Educational case description (textbook-style summary). Not derived from the displayed image and not an automated finding."
CASES = [
 ("normal_cxr","XR","Normal chest X-ray","Clear lung fields bilaterally. Normal cardiac silhouette. Sharp costophrenic angles.","No acute cardiopulmonary abnormality in this educational case.","routine"),
 ("pneumonia","XR","Pneumonia","Educational pattern: focal or patchy airspace consolidation, possibly with air bronchograms.","Consolidation pattern as described for educational pneumonia cases.","urgent"),
 ("pleural_effusion","XR","Pleural effusion","Educational pattern: blunting of the costophrenic angle with a meniscus-shaped opacity.","Findings as described for educational pleural effusion cases.","urgent"),
 ("cardiomegaly","XR","Cardiomegaly","Educational pattern: cardiothoracic ratio greater than 0.5 on a PA film.","Enlarged cardiac silhouette as described for educational cardiomegaly cases.","routine"),
 ("pneumothorax","XR","Pneumothorax","Educational pattern: visible visceral pleural line with absent lung markings peripheral to it.","Pneumothorax pattern as described for educational cases.","critical"),
 ("atelectasis","XR","Atelectasis","Educational pattern: linear or wedge opacity with volume loss and possible fissure displacement.","Volume-loss pattern as described for educational atelectasis cases.","routine"),
 ("pulmonary_opacity","XR","Pulmonary opacity","Educational pattern: area of increased density in the lung that does not obscure vessels or bronchi.","Nonspecific opacity as described for educational cases.","routine"),
 ("pulmonary_edema","XR","Pulmonary edema","Educational pattern: bilateral perihilar haze, vascular redistribution and septal lines.","Edema pattern as described for educational cases.","urgent"),
 ("lung_nodule","XR","Lung nodule","Educational pattern: well-circumscribed round opacity measuring up to 3 cm.","Solitary nodule pattern as described for educational cases.","routine"),
 ("normal_mri","MRI","Normal brain MRI","Symmetric brain parenchyma. Normal ventricular size. No mass effect or midline shift in this educational case.","No abnormality in this educational case.","routine"),
 ("glioma","MRI","Glioma","Educational pattern: infiltrative intra-axial mass with surrounding T2/FLAIR signal change.","Intra-axial mass pattern as described for educational glioma cases.","urgent"),
 ("meningioma","MRI","Meningioma","Educational pattern: extra-axial, dural-based, well-circumscribed mass, often homogeneously enhancing.","Extra-axial mass pattern as described for educational meningioma cases.","routine"),
 ("pituitary_tumor","MRI","Pituitary tumor","Educational pattern: sellar/suprasellar mass, possibly with suprasellar extension.","Sellar mass pattern as described for educational pituitary tumor cases.","routine")]
def illustrate(key, mod, path):
    im = Image.new("L", (512, 512), 12); d = ImageDraw.Draw(im)
    if mod == "XR":
        d.ellipse([60, 80, 240, 430], fill=70); d.ellipse([272, 80, 452, 430], fill=70); d.rectangle([236, 60, 276, 460], fill=140)
        heart = (300, 300, 330) if key == "cardiomegaly" else (205, 300, 290)
        d.ellipse([heart[0] - 20, heart[1] - 20, heart[2] + 40, 430], fill=150)
        if key == "pleural_effusion": d.pieslice([60, 330, 240, 470], 0, 180, fill=170)
        if key in ("pneumonia", "pulmonary_opacity"): d.ellipse([320, 180, 420, 270], fill=130)
        if key == "lung_nodule": d.ellipse([340, 160, 372, 192], fill=170)
        if key == "pneumothorax": d.rectangle([60, 80, 110, 400], fill=15)
        if key == "pulmonary_edema": d.ellipse([110, 200, 200, 330], fill=110); d.ellipse([320, 200, 410, 330], fill=110)
        if key == "atelectasis": d.polygon([(120, 130), (220, 150), (130, 220)], fill=140)
    else:
        d.ellipse([80, 50, 432, 470], fill=60); d.ellipse([110, 80, 402, 440], fill=95); d.ellipse([225, 200, 250, 290], fill=20); d.ellipse([262, 200, 287, 290], fill=20)
        if key == "glioma": d.ellipse([300, 150, 370, 230], fill=170)
        if key == "meningioma": d.ellipse([350, 220, 410, 290], fill=160)
        if key == "pituitary_tumor": d.ellipse([230, 330, 285, 380], fill=160)
    d.rectangle([0, 0, 511, 22], fill=0); d.text((8, 6), "SCHEMATIC ILLUSTRATION - NOT A REAL SCAN", fill=255); im.save(path)
def seed():
    r = random.Random(42); c = conn(); today = dt.date(2026, 12, 15)
    first = ["Aarav","Diya","Rohan","Meera","Kabir","Anaya","Vikram","Ishita","Arjun","Sana","Neel","Tara","Dev","Riya","Karan"]; last = ["Sharma","Iyer","Nair","Menon","Reddy","Das","Khan","Patel","Rao","Gupta"]
    for k, mod, t, f, i, pr in CASES: c.execute("INSERT INTO cases(key,modality,title,findings,impression,source,priority) VALUES(?,?,?,?,?,?,?)", (k, mod, t, f, i, SRC, pr))
    revs = ["Dr. Reviewer A (demo)", "Dr. Reviewer B (demo)", "Dr. Reviewer C (demo)"]
    for n in range(1, 31):
        c.execute("INSERT INTO patients(pid,name,age,gender,created_at) VALUES(?,?,?,?,?)", (f"SYN-{n:04d}", f"{r.choice(first)} {r.choice(last)} (fictional)", r.randint(18, 84), r.choice(["Female", "Male"]), now()))
        case = n if n <= 13 else None; mod = CASES[n - 1][1] if case else r.choice(["XR", "MRI"])
        pri = CASES[n - 1][5] if case else "routine"; rv = r.choice(["pending", "pending", "under_review", "completed"])
        c.execute("INSERT INTO studies(study_uid,patient_id,modality,region,study_date,department,review_status,priority,case_id,reviewer,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                  (f"STU-{n:05d}", n, mod, "Chest" if mod == "XR" else "Brain", (today - dt.timedelta(days=r.randint(0, 60))).isoformat(), r.choice(["Emergency", "Pulmonology", "Neurology", "Radiology"]), rv, pri, case, r.choice(revs) if rv != "pending" else None, now()))
        if case:
            key = CASES[n - 1][0]; fn = f"demo_{key}.png"; illustrate(key, mod, os.path.join(UPLOADS, fn))
            c.execute("INSERT INTO images(study_id,filename,preview,original_name,kind,width,height,slice_number,meta,processing_ms,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)", (n, fn, fn, fn, "demo_illustration", 512, 512, 1, "{}", None, now()))
    c.commit(); c.close()
