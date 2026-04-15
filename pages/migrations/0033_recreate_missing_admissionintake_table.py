from django.db import migrations


def recreate_admissionintake_table_if_missing(apps, schema_editor):
    AdmissionIntake = apps.get_model("pages", "AdmissionIntake")
    existing_tables = set(schema_editor.connection.introspection.table_names())
    table_name = AdmissionIntake._meta.db_table

    if table_name not in existing_tables:
        schema_editor.create_model(AdmissionIntake)


class Migration(migrations.Migration):
    dependencies = [
        ("pages", "0032_institutionvideo_rename_campusstat_institutionstat_and_more"),
    ]

    operations = [
        migrations.RunPython(
            recreate_admissionintake_table_if_missing,
            migrations.RunPython.noop,
        ),
    ]
