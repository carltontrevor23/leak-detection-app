# detection/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Q
from django.http import JsonResponse
from datetime import timedelta

from .forms import ImageUploadForm, SensorDataForm
from .models import PipelineInspection, SensorReading, Report
from .services.yolo_service import YOLOService


# ─────────────────────────────────────────────
#  DASHBOARD
# ─────────────────────────────────────────────

def dashboard_view(request):
    """Landing page – summary stats and recent activity."""
    total_inspections = PipelineInspection.objects.count()
    leaks_detected    = PipelineInspection.objects.filter(detection_count__gt=0).count()
    safe_inspections  = total_inspections - leaks_detected
    sensor_readings   = SensorReading.objects.count()

    # Recent 5 inspections for activity feed
    recent_inspections = PipelineInspection.objects.select_related().order_by('-created_at')[:5]

    # Last-7-days trend (inspections per day)
    today = timezone.now().date()
    trend = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = PipelineInspection.objects.filter(created_at__date=day).count()
        trend.append({'label': day.strftime('%a'), 'count': count})

    context = {
        'total_inspections': total_inspections,
        'leaks_detected':    leaks_detected,
        'safe_inspections':  safe_inspections,
        'sensor_readings':   sensor_readings,
        'recent_inspections': recent_inspections,
        'trend': trend,
    }
    return render(request, 'detection/dashboard.html', context)


# ─────────────────────────────────────────────
#  IMAGE DETECTION  (YOLOv8)
# ─────────────────────────────────────────────

def upload_view(request):
    """Image upload + YOLOv8 detection."""
    form = ImageUploadForm()

    if request.method == 'POST':
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES['image']
            conf          = form.cleaned_data.get('confidence_threshold') or 0.25

            inspection = PipelineInspection.objects.create(
                uploaded_image   = uploaded_file,
                original_filename= uploaded_file.name,
            )

            try:
                prediction = YOLOService.predict(
                    image_path    = inspection.uploaded_image.path,
                    conf_threshold= conf,
                )
                inspection.result_image    = prediction['result_image_path']
                inspection.detections_json = prediction['detections']
                inspection.detection_count = prediction['detection_count']
                inspection.save()

                messages.success(
                    request,
                    f"Detection complete – {prediction['detection_count']} object(s) found."
                )
                return redirect('detection:result', pk=inspection.pk)

            except Exception as e:
                inspection.delete()
                messages.error(request, f'Prediction failed: {e}')

    return render(request, 'detection/upload.html', {'form': form})


def result_view(request, pk):
    """Display YOLOv8 results for a single inspection."""
    inspection = get_object_or_404(PipelineInspection, pk=pk)
    return render(request, 'detection/result.html', {'inspection': inspection})


# ─────────────────────────────────────────────
#  SENSOR DATA  (Transformer – placeholder)
# ─────────────────────────────────────────────

def sensor_view(request):
    """Sensor data entry form – Transformer model (not yet integrated)."""
    form = SensorDataForm()

    if request.method == 'POST':
        form = SensorDataForm(request.POST)
        if form.is_valid():
            reading = SensorReading.objects.create(**form.cleaned_data)

            # ── Transformer inference hook (replace when model is ready) ──
            try:
                from services.transformer_service import TransformerService
                result = TransformerService.predict(form.cleaned_data)
                reading.prediction_result = result.get('prediction', 'Unknown')
                reading.prediction_score  = result.get('probability', None)
                reading.save()
                messages.success(request, 'Sensor data analysed successfully.')
                return redirect('detection:sensor_result', pk=reading.pk)
            except NotImplementedError:
                reading.prediction_result = 'PENDING'
                reading.save()
                messages.info(
                    request,
                    'Sensor data saved. Transformer model integration is in progress – '
                    'results will appear once the model is deployed.'
                )
                return redirect('detection:sensor_result', pk=reading.pk)
            except Exception as e:
                messages.error(request, f'Analysis failed: {e}')

    return render(request, 'detection/sensor.html', {'form': form})


def sensor_result_view(request, pk):
    """Display result for a single sensor reading."""
    reading = get_object_or_404(SensorReading, pk=pk)
    return render(request, 'detection/sensor_result.html', {'reading': reading})


# ─────────────────────────────────────────────
#  HISTORY
# ─────────────────────────────────────────────

def history_view(request):
    """Paginated history of all detections and sensor readings."""
    # Filter controls
    filter_type = request.GET.get('type', 'all')   # all | image | sensor
    filter_result = request.GET.get('result', '')   # leak | safe | ''

    inspections = PipelineInspection.objects.order_by('-created_at')
    sensors     = SensorReading.objects.order_by('-created_at')

    if filter_result == 'leak':
        inspections = inspections.filter(detection_count__gt=0)
    elif filter_result == 'safe':
        inspections = inspections.filter(detection_count=0)

    context = {
        'inspections':  inspections[:50],
        'sensors':      sensors[:50],
        'filter_type':  filter_type,
        'filter_result':filter_result,
    }
    return render(request, 'detection/history.html', context)


# ─────────────────────────────────────────────
#  REPORTS
# ─────────────────────────────────────────────

def reports_view(request):
    """Summary reports page."""
    from django.db.models.functions import TruncDay
    from django.db.models import Avg

    # Daily inspection count over last 30 days
    last_30 = timezone.now() - timedelta(days=30)
    daily = (
        PipelineInspection.objects
        .filter(created_at__gte=last_30)
        .annotate(day=TruncDay('created_at'))
        .values('day')
        .annotate(total=Count('id'), leaks=Count('id', filter=Q(detection_count__gt=0)))
        .order_by('day')
    )

    # Top labels detected
    from collections import Counter
    all_detections = PipelineInspection.objects.exclude(detections_json=[]).values_list('detections_json', flat=True)
    label_counts = Counter()
    for det_list in all_detections:
        for det in det_list:
            label_counts[det.get('label', 'unknown')] += 1

    context = {
        'daily_data': list(daily),
        'label_counts': label_counts.most_common(10),
        'total_inspections': PipelineInspection.objects.count(),
        'total_leaks': PipelineInspection.objects.filter(detection_count__gt=0).count(),
        'total_sensors': SensorReading.objects.count(),
    }
    return render(request, 'detection/reports.html', context)


# ─────────────────────────────────────────────
#  SETTINGS
# ─────────────────────────────────────────────

def settings_view(request):
    """Application settings page (UI placeholder)."""
    from django.conf import settings as django_settings
    context = {
        'yolo_model_path': getattr(django_settings, 'YOLO_MODEL_PATH', 'Not configured'),
        'media_root':      getattr(django_settings, 'MEDIA_ROOT', ''),
        'debug':           getattr(django_settings, 'DEBUG', False),
    }
    return render(request, 'detection/settings.html', context)


def api_test_view(request):
    """Simple JSON endpoint used to verify the API routes are wired correctly."""
    return JsonResponse({'status': 'ok', 'service': 'detection'})
