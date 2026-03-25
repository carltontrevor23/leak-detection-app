from django.apps import AppConfig
 
 
class DetectionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'detection'
 
    def ready(self):
        """Pre-load the YOLOv8 model on server startup."""
        # Import here to avoid circular imports
        try:
            from .services.yolo_service import YOLOService
            YOLOService.get_model()  # loads model into memory once
            print('[DetectionApp] YOLOv8 model loaded successfully.')
        except Exception as e:
            print(f'[DetectionApp] Warning: Could not pre-load model: {e}')
