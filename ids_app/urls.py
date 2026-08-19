from django.urls import path
from . import views
from .views import (
    dashboard,
    start_sniffer_view,
    stop_sniffer_view,
    download_logs_pdf,
    clear_logs,
    scan_network_view
)
urlpatterns = [

    path('', dashboard, name='dashboard'),

    path(
        'start-sniffer/',
        start_sniffer_view,
        name='start_sniffer'
    ),

    path(
        'stop-sniffer/',
        stop_sniffer_view,
        name='stop_sniffer'
    ),
    path(
        'download-logs/',
        download_logs_pdf,
        name='download_logs'
    ),

    path(
        'clear-logs/',
        clear_logs,
        name='clear_logs'
    ),
    path(
        'scan-network/',
        scan_network_view,
        name='scan_network'
    ),
]