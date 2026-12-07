from django.db import migrations


STORE_PRIORITY = {
    "cold-store": 1,
    "electrical": 2,
    "plumbing": 3,
    "timber": 4,
}


def prioritize_stores(apps, schema_editor):
    Store = apps.get_model("stores", "Store")
    for slug, display_order in STORE_PRIORITY.items():
        Store.objects.filter(slug=slug).update(display_order=display_order)


class Migration(migrations.Migration):
    dependencies = [("stores", "0001_initial")]

    operations = [migrations.RunPython(prioritize_stores, migrations.RunPython.noop)]
