import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from monitoring.models import Building, Sensor, EnergyReading, Anomaly

class Command(BaseCommand):
    help = 'Seed SmartGuard with simulated data'

    def handle(self, *args, **kwargs):
        buildings_data = [
            ('Recto Residence', 'household', 'Brgy. Carmen, CDO'),
            ('Xavier University', 'school', 'Corrales Ave, CDO'),
            ('Limketkai Mall', 'business', 'Limketkai Drive, CDO'),
        ]
        buildings = []
        for name, btype, loc in buildings_data:
            b, _ = Building.objects.get_or_create(name=name, defaults={'building_type': btype, 'location': loc})
            buildings.append(b)

        sensors_data = {
            buildings[0]: [('current','Air conditioner','Living room'), ('voltage','Refrigerator','Kitchen')],
            buildings[1]: [('power','Computer lab','2nd floor'), ('power_factor','Projector','Auditorium'), ('current','HVAC','Rooftop')],
            buildings[2]: [('power','Escalator','Ground floor'), ('voltage','Food court','3rd floor'), ('current','Parking lights','Basement')],
        }
        all_sensors = []
        for building, sensor_list in sensors_data.items():
            for stype, appliance, location in sensor_list:
                s, _ = Sensor.objects.get_or_create(
                    building=building, appliance_name=appliance,
                    defaults={'sensor_type': stype, 'location_in_building': location}
                )
                all_sensors.append(s)

        now = timezone.now()
        for sensor in all_sensors:
            if sensor.readings.count() < 100:
                for i in range(120):
                    EnergyReading.objects.create(
                        sensor=sensor,
                        current_amperes=round(random.uniform(0.5, 15.0), 2),
                        voltage_volts=round(random.uniform(215.0, 240.0), 2),
                        power_watts=round(random.uniform(50.0, 3500.0), 2),
                        power_factor=round(random.uniform(0.6, 1.0), 3),
                        timestamp=now - timedelta(hours=i)
                    )

        anomaly_types = ['spike', 'overload', 'fault', 'power_factor']
        for sensor in all_sensors:
            if sensor.anomalies.count() < 10:
                for i in range(12):
                    Anomaly.objects.create(
                        sensor=sensor,
                        anomaly_type=random.choice(anomaly_types),
                        severity_score=round(random.uniform(1.0, 10.0), 2),
                        alert_sent=random.choice([True, False]),
                        resolved=random.choice([True, False]),
                    )

        self.stdout.write(self.style.SUCCESS('Data seeded successfully!'))