from django.db import models

class Device(models.Model):

    STATUS_CHOICES = [
        ('SAFE', 'Safe'),
        ('SUSPICIOUS', 'Suspicious'),
    ]

    ip_address = models.GenericIPAddressField(
        unique=True
    )

    mac_address = models.CharField(
        max_length=100
    )

    hostname = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SAFE'
    )

    last_seen = models.DateTimeField(
        auto_now=True
    )
    
    suspicious_since = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.ip_address
    
class Alert(models.Model):

    source_ip = models.GenericIPAddressField()

    attack_type = models.CharField(max_length=100)

    severity = models.CharField(
        max_length=20,
        default='HIGH'
    )

    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.source_ip} - {self.attack_type}"