# detection/forms.py

from django import forms
from django.utils import timezone


# ── Constants ─────────────────────────────────────────────────────────────────
ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp']
MAX_UPLOAD_SIZE_MB  = 10


# ── Image Upload Form ─────────────────────────────────────────────────────────

class ImageUploadForm(forms.Form):
    image = forms.ImageField(
        label    ='Select Pipeline Image',
        help_text=f'Accepted: JPG, PNG, WEBP · Max size: {MAX_UPLOAD_SIZE_MB} MB',
        widget   =forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
    )
    confidence_threshold = forms.FloatField(
        min_value=0.10,
        max_value=1.00,
        initial  =0.25,
        required =False,
        label    ='Confidence Threshold',
        help_text='Minimum score to display a detection (0.10 – 1.00)',
        widget   =forms.NumberInput(attrs={
            'class': 'form-control',
            'step' : '0.05',
            'min'  : '0.10',
            'max'  : '1.00',
        }),
    )

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image:
            if image.size > MAX_UPLOAD_SIZE_MB * 1024 * 1024:
                raise forms.ValidationError(
                    f'Image must be smaller than {MAX_UPLOAD_SIZE_MB} MB.'
                )
            if hasattr(image, 'content_type') and image.content_type not in ALLOWED_IMAGE_TYPES:
                raise forms.ValidationError('Only JPEG, PNG, and WebP images are accepted.')
        return image


# ── Sensor Data Form (Transformer model – placeholder) ────────────────────────

class SensorDataForm(forms.Form):
    """
    Captures pipeline sensor readings for the future Transformer model.
    All widget classes are pre-set for Bootstrap 5.
    """

    # ── Required fields ───────────────────────────────────────────────────────
    pipeline_id = forms.CharField(
        max_length=100,
        label    ='Pipeline / Asset ID',
        help_text='e.g. LINE-A-042, VALVE-07',
        widget   =forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'LINE-A-042'}),
    )
    reading_timestamp = forms.DateTimeField(
        label    ='Reading Timestamp',
        help_text='Date and time of the sensor reading (YYYY-MM-DD HH:MM)',
        initial  =timezone.now,
        widget   =forms.DateTimeInput(
            attrs={'class': 'form-control', 'type': 'datetime-local'},
            format='%Y-%m-%dT%H:%M',
        ),
        input_formats=['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M'],
    )
    pressure_bar = forms.FloatField(
        label    ='Pressure (bar)',
        help_text='Typical range: 0 – 300 bar',
        widget   =forms.NumberInput(attrs={
            'class': 'form-control', 'step': '0.1', 'min': '0', 'placeholder': '85.0',
        }),
    )
    flow_rate_m3h = forms.FloatField(
        label    ='Flow Rate (m³/h)',
        help_text='Volumetric flow rate',
        widget   =forms.NumberInput(attrs={
            'class': 'form-control', 'step': '0.1', 'min': '0', 'placeholder': '120.5',
        }),
    )
    temperature_c = forms.FloatField(
        label    ='Temperature (°C)',
        help_text='Fluid / ambient temperature',
        widget   =forms.NumberInput(attrs={
            'class': 'form-control', 'step': '0.1', 'placeholder': '42.0',
        }),
    )
    vibration_mm_s = forms.FloatField(
        label    ='Vibration (mm/s)',
        help_text='RMS vibration velocity',
        widget   =forms.NumberInput(attrs={
            'class': 'form-control', 'step': '0.01', 'min': '0', 'placeholder': '1.2',
        }),
    )

    # ── Optional fields ───────────────────────────────────────────────────────
    acoustic_db = forms.FloatField(
        label    ='Acoustic Level (dB)',
        required =False,
        help_text='Leave blank if sensor not available',
        widget   =forms.NumberInput(attrs={
            'class': 'form-control', 'step': '0.1', 'placeholder': '65.0',
        }),
    )
    moisture_pct = forms.FloatField(
        label    ='Moisture Content (%)',
        required =False,
        min_value=0,
        max_value=100,
        help_text='Leave blank if sensor not available',
        widget   =forms.NumberInput(attrs={
            'class': 'form-control', 'step': '0.1', 'min': '0', 'max': '100',
            'placeholder': '2.5',
        }),
    )
    sensor_location = forms.CharField(
        max_length=200,
        required =False,
        label    ='Sensor Location / Description',
        widget   =forms.TextInput(attrs={
            'class': 'form-control', 'placeholder': 'North pump station, inlet header',
        }),
    )
