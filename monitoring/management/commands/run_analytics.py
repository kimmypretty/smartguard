from django.core.management.base import BaseCommand
from django.db.models import Max, Avg, Count
from django.db.models.functions import ExtractHour
from monitoring.models import Building, Sensor, EnergyReading, Anomaly

class Command(BaseCommand):
    help = 'Run SmartGuard analytics'

    def handle(self, *args, **kwargs):

        print("\n=== Q1: Highest energy spikes per building ===")
        for building in Building.objects.all():
            top = (EnergyReading.objects
                   .filter(sensor__building=building)
                   .values('sensor__appliance_name')
                   .annotate(max_power=Max('power_watts'))
                   .order_by('-max_power')
                   .first())
            if top:
                print(f"  {building.name}: {top['sensor__appliance_name']} — {top['max_power']}W")

        print("\n=== Q2: Time periods with highest overload risk ===")
        risk = (EnergyReading.objects
                .annotate(hour=ExtractHour('timestamp'))
                .values('hour')
                .annotate(avg_power=Avg('power_watts'))
                .order_by('-avg_power')[:5])
        for r in risk:
            print(f"  Hour {r['hour']:02d}:00 — avg power: {r['avg_power']:.1f}W")

        print("\n=== Q3: Anomaly count by building type ===")
        by_type = (Building.objects
                   .values('building_type')
                   .annotate(anomaly_count=Count('sensors__anomalies'))
                   .order_by('-anomaly_count'))
        for b in by_type:
            print(f"  {b['building_type']}: {b['anomaly_count']} anomalies")

        print("\n=== Q4: Low power factor sensors vs fault anomalies ===")
        low_pf_sensors = (EnergyReading.objects
                          .values('sensor')
                          .annotate(avg_pf=Avg('power_factor'))
                          .filter(avg_pf__lt=0.8)
                          .values_list('sensor', flat=True))
        fault_count = Anomaly.objects.filter(sensor__in=low_pf_sensors, anomaly_type='fault').count()
        total_faults = Anomaly.objects.filter(anomaly_type='fault').count()
        print(f"  Faults on low-PF sensors: {fault_count} / {total_faults} total faults")

        print("\n=== Q5: Alert effectiveness on energy consumption ===")
        sensors_with_alerts = Anomaly.objects.filter(alert_sent=True).values_list('sensor', flat=True).distinct()
        sensors_without_alerts = Anomaly.objects.filter(alert_sent=False).values_list('sensor', flat=True).distinct()
        avg_with = EnergyReading.objects.filter(sensor__in=sensors_with_alerts).aggregate(a=Avg('power_watts'))['a']
        avg_without = EnergyReading.objects.filter(sensor__in=sensors_without_alerts).aggregate(a=Avg('power_watts'))['a']
        print(f"  Avg power (alert sent): {avg_with:.1f}W")
        print(f"  Avg power (no alert):   {avg_without:.1f}W")