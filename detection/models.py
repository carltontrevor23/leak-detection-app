# detection/models.py

from django.db import models


class PipelineInspection(models.Model):
    """Stores an uploaded image and its YOLOv8 detection results."""

    # Image files
    uploaded_image    = models.ImageField(upload_to='uploads/')
    result_image      = models.ImageField(upload_to='results/', blank=True, null=True)

    # Metadata
    original_filename = models.CharField(max_length=255)
    detection_count   = models.IntegerField(default=0)
    created_at        = models.DateTimeField(auto_now_add=True)

    # Store detections as JSON list
    detections_json   = models.JSONField(default=list)

    # Optional notes
    notes             = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['-created_at']
        verbose_name        = 'Pipeline Inspection'
        verbose_name_plural = 'Pipeline Inspections'

    def __str__(self):
        return f'Inspection #{self.id} – {self.detection_count} detection(s) – {self.created_at:%Y-%m-%d %H:%M}'

    @property
    def status_label(self):
        return 'LEAK DETECTED' if self.detection_count > 0 else 'CLEAR'

    @property
    def status_css(self):
        return 'danger' if self.detection_count > 0 else 'success'


class SensorReading(models.Model):
    """
    Stores sensor/tabular data for the future Transformer model.
    Fields mirror a typical oil & gas pipeline sensor suite.
    """

    # ── Sensor readings ──────────────────────────────────────────────────
    pressure_bar         = models.FloatField(verbose_name='Pressure (bar)')
    flow_rate_m3h        = models.FloatField(verbose_name='Flow Rate (m³/h)')
    temperature_c        = models.FloatField(verbose_name='Temperature (°C)')
    vibration_mm_s       = models.FloatField(verbose_name='Vibration (mm/s)')
    acoustic_db          = models.FloatField(verbose_name='Acoustic Level (dB)', blank=True, null=True)
    moisture_pct         = models.FloatField(verbose_name='Moisture (%)', blank=True, null=True)

    # ── Location / asset metadata ─────────────────────────────────────────
    pipeline_id          = models.CharField(max_length=100, verbose_name='Pipeline / Asset ID')
    sensor_location      = models.CharField(max_length=200, blank=True, verbose_name='Sensor Location')

    # ── Timestamps ────────────────────────────────────────────────────────
    reading_timestamp    = models.DateTimeField(verbose_name='Reading Timestamp')
    created_at           = models.DateTimeField(auto_now_add=True)

    # ── Transformer model output (populated once model is integrated) ─────
    prediction_result    = models.CharField(max_length=50, blank=True, default='')
    prediction_score     = models.FloatField(blank=True, null=True, verbose_name='Confidence Score')

    class Meta:
        ordering = ['-created_at']
        verbose_name        = 'Sensor Reading'
        verbose_name_plural = 'Sensor Readings'

    def __str__(self):
        return f'Sensor Reading #{self.id} – {self.pipeline_id} – {self.created_at:%Y-%m-%d %H:%M}'

    @property
    def prediction_css(self):
        mapping = {
            'LEAK': 'danger',
            'WARNING': 'warning',
            'NORMAL': 'success',
            'PENDING': 'secondary',
        }
        return mapping.get(self.prediction_result.upper(), 'secondary')


class Report(models.Model):
    """Optional: saved summary reports."""
    title      = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    content    = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
