# 🛡️ Intrusion Detection System (IDS)

A real-time network **Intrusion Detection System** built with **Python, Django, and Scapy**. The system monitors live network traffic, tracks source IP behavior, identifies suspicious network activity, stores alerts, and presents the results through a real-time web dashboard.

This project was developed as a **minor project for cybersecurity and network traffic monitoring**.

---

## 🚀 Features

* 🔍 Real-time network packet capture using Scapy
* 🌐 Source and destination IP tracking
* 📊 Real-time traffic monitoring dashboard
* 🚨 Behavioral anomaly detection
* 🔎 Port scan detection
* 🌊 High-traffic / possible flood detection
* 🛡️ Trusted/ignored IP management
* 🗄️ Persistent alert storage using Django models
* 📋 Real-time alert logs
* 🔊 Audio alert notification for detected attacks
* 📥 Downloadable logs
* 🧹 Clear alert history
* 👨‍💻 Django Admin panel
* 🐧 Kali Linux compatible testing environment
* 💻 Windows-based local deployment

---

## 🧠 How It Works

The IDS follows a simple real-time monitoring pipeline:

```text
              Network Traffic
                     │
                     ▼
              ┌─────────────┐
              │    Scapy    │
              │ Packet      │
              │ Capture     │
              └──────┬──────┘
                     │
                     ▼
             Packet Information
                     │
          ┌──────────┴──────────┐
          │                     │
          ▼                     ▼
     IP Tracking          TCP Analysis
          │                     │
          └──────────┬──────────┘
                     ▼
             Behavior Analysis
                     │
          ┌──────────┴──────────┐
          │                     │
          ▼                     ▼
       Normal              Suspicious
       Traffic              Activity
          │                     │
          │            ┌────────┴────────┐
          │            │                 │
          │            ▼                 ▼
          │       Port Scan        High Traffic
          │       Detection         Detection
          │            │                 │
          └────────────┴────────┬────────┘
                                ▼
                         Django Database
                                │
                                ▼
                       Real-Time Dashboard
```

---

## 🔎 Detection Mechanisms

### Port Scan Detection

The system monitors TCP traffic and tracks connection attempts from individual source IP addresses.

A rapid sequence of TCP SYN attempts can indicate reconnaissance or port-scanning behavior.

Example:

```text
Kali Linux
    │
    │ TCP SYN requests
    ▼
Windows Host
    │
    ▼
IDS
    │
    └──► Port Scan Detected
```

### High Traffic Detection

The IDS maintains a packet-rate measurement for each source IP.

When traffic exceeds the configured threshold for a sustained period, the system generates a possible flood/anomaly alert.

Example:

```text
Normal traffic
      │
      ▼
Packet rate increases
      │
      ▼
Threshold exceeded
      │
      ▼
⚠️ High Traffic (Possible Flood)
```

> **Note:** This is behavioral anomaly detection, not a guarantee of identifying every type of DoS/DDoS attack.

---

## 🛡️ Trusted IP / Ignore List

The system includes an `IgnoredIP` model that allows administrators to add trusted IP addresses.

Ignored addresses are loaded by the sniffer and excluded from detection.

This helps reduce false positives from:

* Trusted devices
* Network gateways
* Known internal systems
* Development/test machines

IP addresses can be managed through the Django Admin panel.

---

## 📊 Dashboard

The Django dashboard provides real-time visibility into network activity.

It can display:

* Normal traffic
* Detected attacks
* Source IP addresses
* Attack type
* Alert history
* Traffic statistics
* Attack statistics
* Real-time activity
* Audio notification for alerts

---

## 🧰 Technology Stack

| Technology | Purpose                             |
| ---------- | ----------------------------------- |
| Python     | Core programming language           |
| Django     | Web framework and backend           |
| Scapy      | Network packet capture and analysis |
| SQLite     | Local database                      |
| HTML       | Dashboard structure                 |
| CSS        | Dashboard styling                   |
| JavaScript | Real-time dashboard functionality   |
| Kali Linux | Security testing environment        |
| Nmap       | Controlled port-scan testing        |
| Npcap      | Windows packet capture support      |

---

## 📁 Project Structure

```text
Intrusion-Detection-System/
│
├── ids_app/
│   ├── migrations/
│   ├── static/
│   │   └── sounds/
│   │       └── beep.mp3
│   ├── management/
│   ├── admin.py
│   ├── models.py
│   ├── scanner.py
│   ├── sniffer.py
│   ├── urls.py
│   └── views.py
│
├── ids_project/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── ml_models/
│   ├── ids_model.pkl
│   ├── traffic_dataset.csv
│   └── train_model.py
│
├── templates/
│   └── dashboard.html
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/Shashank-712/Intrusion-Detection-System.git
cd Intrusion-Detection-System
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\activate
```

Linux/Kali:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Create Django administrator

```bash
python manage.py createsuperuser
```

Follow the prompts to create the admin account.

---

## ▶️ Running the Project

The project requires two processes.

### Terminal 1 — Django server

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

Dashboard:

```text
http://127.0.0.1:8000/dashboard/
```

Django Admin:

```text
http://127.0.0.1:8000/admin/
```

### Terminal 2 — Network IDS

Open another terminal and activate the same virtual environment.

Then run:

```bash
python ids_app/sniffer.py
```

You should see:

```text
🔍 Live IDS Started...
```

The sniffer continuously monitors network traffic and stores detected events in the database.

---

## 🧪 Controlled Security Testing

For controlled testing, a Kali Linux virtual machine can be placed on the same network as the Windows host.

Example environment:

```text
Kali Linux VM
IP: 10.x.x.x
       │
       │ Controlled test traffic
       ▼
Windows Host
IP: 10.x.x.x
       │
       ▼
Django + Scapy IDS
```

### Port Scan Test

A controlled Nmap scan can be performed against your own test machine:

```bash
nmap -sT -T4 -p 1-500 <YOUR_TEST_MACHINE_IP>
```

For environments where raw packet scanning is permitted:

```bash
sudo nmap -sS -T4 -p 1-500 <YOUR_TEST_MACHINE_IP>
```

The IDS can identify rapid TCP scanning behavior and generate a:

```text
⚠️ Port Scan Detected
```

alert.

> Only perform security testing against systems you own or have explicit authorization to test.

---

## 🔊 Alert System

When suspicious behavior is detected, the system:

1. Identifies the source IP
2. Determines the behavioral category
3. Creates an alert
4. Stores the alert in the Django database
5. Displays the alert on the dashboard
6. Triggers the dashboard notification sound

Example:

```text
⚠️ Port Scan Detected from 10.85.164.169
```

or:

```text
⚠️ High Traffic (Possible Flood) from 10.85.164.169
```

---

## 🗄️ Alert Data

Alerts contain information such as:

```text
Timestamp
Source IP
Destination IP
Attack status
Attack type
Alert message
```

This allows the dashboard to provide historical visibility into detected events.

---

## 🎯 Project Objectives

The main objectives of this project are:

* Monitor network traffic in real time
* Understand packet-level network monitoring
* Detect suspicious traffic behavior
* Identify reconnaissance patterns
* Track potentially malicious source IP addresses
* Reduce false positives using trusted IP filtering
* Provide a simple security monitoring dashboard
* Demonstrate practical cybersecurity concepts

---

## ⚠️ Limitations

This project is intended as an educational and academic IDS implementation.

Current limitations include:

* Detection is focused on selected behavioral patterns
* Packet visibility can depend on the operating system, network adapter, firewall, and capture configuration
* High traffic does not necessarily mean a confirmed DoS/DDoS attack
* Port scanning detection can produce false positives in certain environments
* The system does not replace enterprise IDS/IPS solutions such as Suricata or Snort
* Encrypted traffic limits the amount of application-level information available to the IDS

---

## 🔮 Future Improvements

Possible future enhancements include:

* Machine-learning-based flow classification
* More network-flow features
* Improved attack classification
* Brute-force detection
* DNS anomaly detection
* ARP spoofing detection
* SYN-flood-specific detection
* Automatic IP blocking
* GeoIP visualization
* WebSocket-based dashboard updates
* Email/Telegram notifications
* PCAP export for forensic analysis
* Advanced threat scoring
* Integration with Suricata/Snort
* Containerized deployment
* PostgreSQL production database

---

## 👨‍💻 Author

**Shashank Rawat**

Computer Science Engineering Student

GitHub:
https://github.com/Shashank-712

Project Repository:
https://github.com/Shashank-712/Intrusion-Detection-System

---

## 📜 Disclaimer

This project is developed for **educational, research, and authorized security-testing purposes**.

Only monitor or test networks and systems that you own or have explicit permission to assess.

---
