from django.db import models

class Building(models.Model):
    BUILDING_TYPES = [('household', 'Household'), ('school', 'School'), ('business', 'Business'), ('government', 'Government')]
    name = models.CharField(max_length=100)
    building_type = models.CharField(max_length=20, choices=BUILDING_TYPES)
    location = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Sensor(models.Model):
    SENSOR_TYPES = [('current', 'Current'), ('voltage', 'Voltage'), ('power', 'Power'), ('power_factor', 'Power Factor')]
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='sensors')
    sensor_type = models.CharField(max_length=20, choices=SENSOR_TYPES)
    appliance_name = models.CharField(max_length=100)
    location_in_building = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    installed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.appliance_name} ({self.building.name})"

class EnergyReading(models.Model):
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name='readings')
    current_amperes = models.FloatField()
    voltage_volts = models.FloatField()
    power_watts = models.FloatField()
    power_factor = models.FloatField()  # 0.0 to 1.0
    timestamp = models.DateTimeField()

    def __str__(self):
        return f"{self.sensor} @ {self.timestamp}"

class Anomaly(models.Model):
    ANOMALY_TYPES = [
        ('spike', 'Energy Spike'),
        ('overload', 'Overload'),
        ('fault', 'Electrical Fault'),
        ('power_factor', 'Power Factor Degradation'),
    ]
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name='anomalies')
    anomaly_type = models.CharField(max_length=20, choices=ANOMALY_TYPES)
    severity_score = models.FloatField()   # e.g. 0.0 to 10.0
    alert_sent = models.BooleanField(default=False)
    resolved = models.BooleanField(default=False)
    detected_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.anomaly_type} on {self.sensor}"