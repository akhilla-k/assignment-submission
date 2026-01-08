from django.db import migrations


def add_more_subjects(apps, schema_editor):
    Department = apps.get_model('portal', 'Department')
    Subject = apps.get_model('portal', 'Subject')

    subjects_to_add = [
        # Computer Science
        ('Operating Systems', 'CS201', 'CS'),
        ('Databases', 'CS202', 'CS'),
        ('Computer Networks', 'CS203', 'CS'),

        # AI & Data Science
        ('Deep Learning', 'AI201', 'AI'),
        ('Data Mining', 'AI202', 'AI'),
        ('Natural Language Processing', 'AI203', 'AI'),

        # Civil Engineering
        ('Geotechnical Engineering', 'CIV201', 'CIV'),
        ('Transportation Engineering', 'CIV202', 'CIV'),
        ('Environmental Engineering', 'CIV203', 'CIV'),

        # Mechanical Engineering
        ('Mechanics of Materials', 'MECH201', 'MECH'),
        ('Machine Design', 'MECH202', 'MECH'),
        ('Dynamics', 'MECH203', 'MECH'),
    ]

    for name, code, dept_code in subjects_to_add:
        try:
            dept = Department.objects.get(code=dept_code)
            Subject.objects.get_or_create(name=name, code=code, department=dept)
        except Department.DoesNotExist:
            # Department missing; skip
            continue


def remove_more_subjects(apps, schema_editor):
    Subject = apps.get_model('portal', 'Subject')
    codes = ['CS201','CS202','CS203','AI201','AI202','AI203','CIV201','CIV202','CIV203','MECH201','MECH202','MECH203']
    Subject.objects.filter(code__in=codes).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('portal', '0004_add_electives'),
    ]

    operations = [
        migrations.RunPython(add_more_subjects, remove_more_subjects),
    ]
