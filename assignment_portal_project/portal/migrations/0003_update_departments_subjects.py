from django.db import migrations


def seed_departments_subjects(apps, schema_editor):
    Department = apps.get_model('portal', 'Department')
    Subject = apps.get_model('portal', 'Subject')

    departments = [
        ('Computer Science', 'CS'),
        ('AI & Data Science', 'AI'),
        ('Civil Engineering', 'CIV'),
        ('Mechanical Engineering', 'MECH'),
    ]

    for name, code in departments:
        Department.objects.get_or_create(name=name, code=code)

    # Ensure subjects for the departments
    cs = Department.objects.get(code='CS')
    ai = Department.objects.get(code='AI')
    civ = Department.objects.get(code='CIV')
    mech = Department.objects.get(code='MECH')

    Subject.objects.get_or_create(name='Data Structures', code='CS101', department=cs)
    Subject.objects.get_or_create(name='Algorithms', code='CS102', department=cs)

    Subject.objects.get_or_create(name='Machine Learning', code='AI101', department=ai)
    Subject.objects.get_or_create(name='AI Foundations', code='AI102', department=ai)

    Subject.objects.get_or_create(name='Structural Analysis', code='CIV101', department=civ)
    Subject.objects.get_or_create(name='Hydraulics', code='CIV102', department=civ)

    Subject.objects.get_or_create(name='Thermodynamics', code='MECH101', department=mech)
    Subject.objects.get_or_create(name='Fluid Mechanics', code='MECH102', department=mech)


def reverse_seed(apps, schema_editor):
    Department = apps.get_model('portal', 'Department')
    Subject = apps.get_model('portal', 'Subject')

    Subject.objects.filter(code__in=['CS101', 'CS102', 'AI101', 'AI102', 'CIV101', 'CIV102', 'MECH101', 'MECH102']).delete()
    Department.objects.filter(code__in=['CS', 'AI', 'CIV', 'MECH']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('portal', '0002_seed_initial_data'),
    ]

    operations = [
        migrations.RunPython(seed_departments_subjects, reverse_seed),
    ]
