# services/yolo_service.py
 
import os
import uuid
from pathlib import Path
 
import cv2
import numpy as np
from ultralytics import YOLO
from django.conf import settings
 
 
class YOLOService:
    """
    Singleton-style service for YOLOv8 inference.
    The model is loaded once when the class is first used.
    """
    _model = None   # class-level: shared across all instances
 
    @classmethod
    def get_model(cls):
        """Lazy-load the model only once."""
        if cls._model is None:
            model_path = settings.YOLO_MODEL_PATH
            if not Path(model_path).exists():
                raise FileNotFoundError(
                    f"YOLOv8 model not found at: {model_path}"
                )
            cls._model = YOLO(str(model_path))
        return cls._model
 
    @classmethod
    def predict(cls, image_path: str, conf_threshold: float = 0.25) -> dict:
        """
        Run inference on an image.
 
        Returns a dict containing:
          - result_image_path: path to the annotated image
          - detections: list of dicts with label, confidence, bbox
          - detection_count: int
        """
        model = cls.get_model()
 
        # Run inference
        results = model.predict(
            source=image_path,
            conf=conf_threshold,
            save=False       # We'll handle saving ourselves
        )
 
        result = results[0]  # Single image → first result
 
        # Parse detections
        detections = []
        for box in result.boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            detections.append({
                'label':      result.names[int(box.cls)],
                'confidence': round(float(box.conf), 4),
                'bbox':       {
                    'x1': int(x1), 'y1': int(y1),
                    'x2': int(x2), 'y2': int(y2)
                }
            })
 
        # Save annotated image to media/results/
        annotated = result.plot()  # numpy array with boxes drawn
        result_dir  = Path(settings.MEDIA_ROOT) / 'results'
        result_dir.mkdir(parents=True, exist_ok=True)
 
        result_filename = f'result_{uuid.uuid4().hex[:8]}.jpg'
        result_full_path = result_dir / result_filename
        cv2.imwrite(str(result_full_path), annotated)
 
        return {
            'result_image_path': f'results/{result_filename}',
            'detections':        detections,
            'detection_count':   len(detections),
        }
