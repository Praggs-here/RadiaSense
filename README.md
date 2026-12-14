# RadiaSense - Explainable Diagnostic Imaging Assistant (X-Ray & MRI)
Pricing-style disclaimers apply: all patients are fictional, demo cases are schematic illustrations (not real scans), and no AI model is connected.

## Run (Windows)
Double-click `start.bat`, or in two terminals:
```
python -m pip install -r backend\requirements.txt
cd backend && python -m uvicorn main:app --port 8001
cd frontend && npm install && npm run dev -- --host 127.0.0.1
```
Open http://127.0.0.1:5174 . API docs: http://127.0.0.1:8001/docs . Tests: `python -m pytest tests -q`. Reset data: stop backend, delete `data\radiasense.db`.

## What it does
Viewer (zoom, pan, brightness, contrast, grayscale, invert, rotate, flip, fullscreen, original vs processed), PNG/JPG/DICOM upload (originals preserved, DICOM slices sorted, safe metadata allowlist),
manual box/polygon annotation in image coordinates (JSON export), educational cases linked only to bundled schematic illustrations, structured reports with PDF/text export, review workflow, audit log.
`backend/prediction_service.py` returns `model_unavailable` until a real model is registered. Future work: ResNet50/VGG16/ViT, Grad-CAM, Mask R-CNN, report generation, vision-language models.
