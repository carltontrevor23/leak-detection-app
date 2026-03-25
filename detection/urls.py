# detection/urls.py

from django.urls import path
from . import views

app_name = 'detection'

urlpatterns = [
    # Dashboard / Landing
    path('',                         views.dashboard_view,    name='dashboard'),

    # Image Detection (YOLOv8)
    path('detect/',                  views.upload_view,       name='upload'),
    path('detect/result/<int:pk>/',  views.result_view,       name='result'),

    # Sensor Data (Transformer – placeholder)
    path('sensor/',                  views.sensor_view,       name='sensor'),
    path('sensor/result/<int:pk>/',  views.sensor_result_view,name='sensor_result'),

    # History
    path('history/',                 views.history_view,      name='history'),

    # Reports
    path('reports/',                 views.reports_view,      name='reports'),

    # Settings
    path('settings/',                views.settings_view,     name='settings'),
]
