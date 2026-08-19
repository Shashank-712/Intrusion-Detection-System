from django.shortcuts import render
from .scanner import scan_network
from .models import Device, Alert
from django.utils import timezone
from datetime import timedelta
import subprocess
from django.db.models import Count


from django.http import JsonResponse

from django.http import HttpResponse
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
sniffer_process = None

def dashboard(request):
    suspicious_devices = Device.objects.filter(
        status='SUSPICIOUS'
    )

    for device in suspicious_devices:

        if device.suspicious_since:

            if timezone.now() - device.suspicious_since > timedelta(seconds=30):

                device.status = 'SAFE'
                device.save()

    devices = Device.objects.all().order_by('-last_seen')

    alerts = Alert.objects.all().order_by('-timestamp')[:10]

    total_attacks = Alert.objects.count()

    attack_data = (
        Alert.objects
        .values('attack_type')
        .annotate(total=Count('id'))
    )

    attack_labels = []
    attack_counts = []

    for attack in attack_data:

        attack_labels.append(
            attack['attack_type']
        )

        attack_counts.append(
            attack['total']
        )

    context = {
        'devices': devices,
        'alerts': alerts,
        'total_attacks': total_attacks,
        'attack_labels': attack_labels,
        'attack_counts': attack_counts,
    }

    return render(
        request,
        'dashboard.html',
        context
    )
from django.http import JsonResponse


def start_sniffer_view(request):

    global sniffer_process

    if sniffer_process is None:

        sniffer_process = subprocess.Popen(
            [
                'python',
                'manage.py',
                'startsniffer'
            ]
        )

        return JsonResponse({
            'status': 'started'
        })

    return JsonResponse({
        'status': 'already_running'
    })

def stop_sniffer_view(request):

    global sniffer_process

    if sniffer_process:

        sniffer_process.terminate()

        sniffer_process = None

        return JsonResponse({
            'status': 'stopped'
        })

    return JsonResponse({
        'status': 'not_running'
    })

def download_logs_pdf(request):

    response = HttpResponse(
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        'attachment; filename="ids_logs.pdf"'
    )

    doc = SimpleDocTemplate(
        response,
        pagesize=letter
    )

    elements = []

    styles = getSampleStyleSheet()

    title = Paragraph(
        'Intrusion Detection System Logs',
        styles['Title']
    )

    elements.append(title)
    elements.append(Spacer(1, 20))

    data = [
        [
            'Source IP',
            'Attack Type',
            'Severity',
            'Timestamp'
        ]
    ]

    alerts = Alert.objects.all().order_by('-timestamp')

    for alert in alerts:

        data.append([
            alert.source_ip,
            alert.attack_type,
            alert.severity,
            str(alert.timestamp)
        ])

    table = Table(data)

    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.black),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.white),
        ('BACKGROUND', (0, 1), (-1, -1), colors.darkgrey),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.white),
    ]))

    elements.append(table)

    doc.build(elements)

    return response

def clear_logs(request):

    Alert.objects.all().delete()

    Device.objects.all().update(
        status='SAFE'
    )

    return JsonResponse({
        'status': 'logs_cleared'
    })

def scan_network_view(request):

    Device.objects.all().delete()

    scan_network()

    return JsonResponse({
        'status': 'network_scanned'
    })