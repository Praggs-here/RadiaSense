"""Model-agnostic prediction interface. Register a real model here later; until then the service refuses to predict."""
MODELS = ["ResNet50", "VGG16", "Vision Transformer", "Multi-label pathology classification", "Brain MRI classification", "Grad-CAM", "Mask R-CNN", "Automated report generation", "Vision-language models"]
RESULT_SCHEMA = dict(model_name=None, model_version=None, modality=None, predicted_labels=[], confidence_scores=[], explanation_heatmap=None, segmentation_mask=None, inference_latency_ms=None, model_limitations=None)
METRICS = ["Accuracy", "Precision", "Recall", "F1-score", "Sensitivity", "Specificity", "ROC-AUC", "Dice", "IoU", "BLEU-4"]
REGISTRY = {}
def status(): return dict(models=[dict(name=m, status="Not connected") for m in MODELS], evaluation={m: "Unavailable - no evaluation results supplied" for m in METRICS}, result_schema=RESULT_SCHEMA)
def predict(modality, image_id=None):
    if not REGISTRY: return dict(status="model_unavailable", message="AI model not connected. Automated findings are unavailable.", result=None)
    raise NotImplementedError
