from scapy.all import ARP, Ether, srp
from .models import Device
import socket
import ipaddress

def get_local_network():

    hostname = socket.gethostname()

    local_ip = socket.gethostbyname(hostname)

    network = ipaddress.ip_network(local_ip + '/24', strict=False)

    return str(network)

def scan_network():

    target_ip = get_local_network()

    Device.objects.all().delete()

    arp = ARP(pdst=target_ip)

    ether = Ether(dst="ff:ff:ff:ff:ff:ff")

    packet = ether / arp

    result = srp(packet, timeout=3, verbose=0)[0]

    devices = []

    for sent, received in result:

        ip = received.psrc
        mac = received.hwsrc

        print(ip, mac)

        device, created = Device.objects.update_or_create(

            ip_address=ip,

            defaults={
                'mac_address': mac
            }
        )

        devices.append(device)

    return devices