from django.db import migrations

from flights.emission_data import EMISSION_DATA


def seed(apps, schema_editor):
    EmissionFactor = apps.get_model("flights", "EmissionFactor")
    for row in EMISSION_DATA:
        EmissionFactor.objects.update_or_create(
            airline=row["airline"],
            aircraft=row["aircraft"],
            defaults={
                "engine": row["engine"],
                "fuel_per_hour": row["fuel"],
                "co2_per_hour": row["co2"],
                "seats": row["seats"],
            },
        )


def unseed(apps, schema_editor):
    apps.get_model("flights", "EmissionFactor").objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("flights", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
