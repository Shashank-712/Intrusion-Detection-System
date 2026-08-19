from scapy.all import sniff, IP, TCP
from collections import defaultdict
import time
import os
import csv
import numpy as np
import joblib

from django.utils import timezone
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import Device, Alert

# ── Constants ────────────────────────────────────────────
SCAN_THRESHOLD  = 20
TIME_WINDOW     = 10
ALERT_COOLDOWN  = 30
DATASET_FILE    = 'ml_models/traffic_dataset.csv'

# ── Load ML model once ───────────────────────────────────
ML_MODEL = joblib.load('ml_models/ids_model.pkl')

# ── State ────────────────────────────────────────────────
scan_tracker   = defaultdict(list)
traffic_stats  = defaultdict(lambda: {
    'packet_count': 0,
    'unique_ports': set(),
    'syn_count': 0,
})
last_alert_time = {}


# ── Helpers ──────────────────────────────────────────────
def save_traffic_features(src_ip):
    stats       = traffic_stats[src_ip]
    file_exists = os.path.isfile(DATASET_FILE)

    with open(DATASET_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['src_ip', 'packet_count', 'unique_ports', 'syn_count'])
        writer.writerow([
            src_ip,
            stats['packet_count'],
            len(stats['unique_ports']),
            stats['syn_count']
        ])


def ml_detect_anomaly(src_ip):
    """Returns -1 for anomaly, 1 for normal (IsolationForest convention)."""
    stats    = traffic_stats[src_ip]
    features = np.array([[
        stats['packet_count'],
        len(stats['unique_ports']),
        stats['syn_count']
    ]])
    return ML_MODEL.predict(features)[0]


def send_ws_alert(src_ip, attack_type, severity):
    """Push alert to frontend via WebSocket."""
    try:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            'alerts_group',
            {
                'type'       : 'send_alert',
                'source_ip'  : src_ip,
                'attack_type': attack_type,
                'severity'   : severity,
            }
        )
    except Exception as e:
        print(f"[WS ERROR] {e}")


def flag_device_suspicious(src_ip):
    try:
        device = Device.objects.get(ip_address=src_ip)
        device.status           = 'SUSPICIOUS'
        device.suspicious_since = timezone.now()
        device.save()
    except Device.DoesNotExist:
        print(f"[WARN] {src_ip} not found in Device table")


# ── Main packet handler ──────────────────────────────────
def process_packet(packet):

    if not (packet.haslayer(IP) and packet.haslayer(TCP)):
        return

    # Only process SYN packets
    if packet[TCP].flags != "S":
        return

    src_ip   = packet[IP].src
    dst_port = packet[TCP].dport

    # ── Feature extraction ───────────────────────────────
    traffic_stats[src_ip]['packet_count']    += 1
    traffic_stats[src_ip]['unique_ports'].add(dst_port)
    traffic_stats[src_ip]['syn_count']       += 1

    # ── Rule-based detection (sliding window) ────────────
    current_time = time.time()
    scan_tracker[src_ip].append((dst_port, current_time))
    scan_tracker[src_ip] = [
        (p, t) for p, t in scan_tracker[src_ip]
        if current_time - t < TIME_WINDOW
    ]

    unique_ports = {p for p, _ in scan_tracker[src_ip]}

    print(f"[PKT] {src_ip} -> Port {dst_port} | "
          f"unique in window: {len(unique_ports)}")

    if len(unique_ports) > SCAN_THRESHOLD:

        # Cooldown check
        if current_time - last_alert_time.get(src_ip, 0) < ALERT_COOLDOWN:
            return

        last_alert_time[src_ip] = current_time
        print(f"[RULE] Port Scan detected from {src_ip}")

        flag_device_suspicious(src_ip)
        save_traffic_features(src_ip)

        # ── ML validation ────────────────────────────────
        ml_result = ml_detect_anomaly(src_ip)
        print(f"[ML] {src_ip} prediction: {'ANOMALY' if ml_result == -1 else 'NORMAL'}")

        if ml_result == -1:
            # Both rule + ML agree → high confidence alert
            print(f"[CONFIRMED] Rule + ML both flagged {src_ip}")
            attack_type = 'Port Scan (ML Confirmed)'
            severity    = 'HIGH'
        else:
            # Rule triggered but ML says normal → lower confidence
            print(f"[SUSPECTED] Rule flagged {src_ip} but ML says normal")
            attack_type = 'Port Scan (Suspected)'
            severity    = 'MEDIUM'

        # ── Alert generation ─────────────────────────────
        Alert.objects.create(
            source_ip   = src_ip,
            attack_type = attack_type,
            severity    = severity
        )

        send_ws_alert(src_ip, attack_type, severity)
        scan_tracker[src_ip] = []


# ── Entry point ──────────────────────────────────────────
def start_sniffer():
    from scapy.all import conf
    conf.iface = conf.route.route("0.0.0.0")[0]
    print(f"[SNIFFER] Starting on interface: {conf.iface}")
    sniff(prn=process_packet, store=False)