from django.db import migrations


def seed_categories(apps, schema_editor):
    Category = apps.get_model("transactions", "Category")
    for category_type, names in {
        "expense": ["Food", "Rent", "Transportation", "Shopping", "Healthcare",
                    "Education", "Entertainment", "Electricity", "Internet", "Other"],
        "income": ["Salary", "Freelancing", "Business", "Investments", "Other"],
    }.items():
        for name in names:
            Category.objects.get_or_create(
                name=name,
                category_type=category_type,
                defaults={"is_default": True},
            )


def remove_categories(apps, schema_editor):
    Category = apps.get_model("transactions", "Category")
    Category.objects.filter(is_default=True).delete()


class Migration(migrations.Migration):
    dependencies = [("transactions", "0001_initial")]
    operations = [migrations.RunPython(seed_categories, remove_categories)]
