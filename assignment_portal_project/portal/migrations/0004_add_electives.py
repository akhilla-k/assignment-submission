from django.db import migrations


def add_electives(apps, schema_editor):
    Department = apps.get_model('portal', 'Department')
    Subject = apps.get_model('portal', 'Subject')

    electives = [
        ('Elective - Applied Computing', 'CS_EL', 'CS'),
        ('Elective - Data Science Basics', 'AI_EL', 'AI'),
        ('Elective - Surveying Basics', 'CIV_EL', 'CIV'),
        ('Elective - Manufacturing Processes', 'MECH_EL', 'MECH'),
    ]

    for name, code, dept_code in electives:
        try:
            dept = Department.objects.get(code=dept_code)
            Subject.objects.get_or_create(name=name, code=code, department=dept)
        except Department.DoesNotExist:
            # Department isn't present; skip
            continue


def remove_electives(apps, schema_editor):
    Subject = apps.get_model('portal', 'Subject')
    Subject.objects.filter(code__in=['CS_EL', 'AI_EL', 'CIV_EL', 'MECH_EL']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('portal', '0003_update_departments_subjects'),
    ]

    operations = [
        migrations.RunPython(add_electives, remove_electives),
    ]
