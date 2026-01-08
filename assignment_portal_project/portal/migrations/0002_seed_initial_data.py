from django.db import migrations


def seed_data(apps, schema_editor):
    Department = apps.get_model('portal', 'Department')
    Subject = apps.get_model('portal', 'Subject')

    cs, _ = Department.objects.get_or_create(name='Computer Science', code='CS')
    math, _ = Department.objects.get_or_create(name='Mathematics', code='MATH')
    eng, _ = Department.objects.get_or_create(name='English', code='ENG')

    Subject.objects.get_or_create(name='Data Structures', code='CS101', department=cs)
    Subject.objects.get_or_create(name='Algorithms', code='CS102', department=cs)
    Subject.objects.get_or_create(name='Calculus', code='MATH101', department=math)
    Subject.objects.get_or_create(name='Linear Algebra', code='MATH102', department=math)
    Subject.objects.get_or_create(name='English Literature', code='ENG101', department=eng)


def reverse_seed(apps, schema_editor):
    Department = apps.get_model('portal', 'Department')
    Subject = apps.get_model('portal', 'Subject')

    Subject.objects.filter(code__in=['CS101', 'CS102', 'MATH101', 'MATH102', 'ENG101']).delete()
    Department.objects.filter(code__in=['CS', 'MATH', 'ENG']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('portal', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_data, reverse_seed),
    ]
