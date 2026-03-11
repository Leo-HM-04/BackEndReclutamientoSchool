from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clients', '0005_clientcontract'),
    ]

    operations = [
        migrations.AlterField(
            model_name='client',
            name='contact_phone',
            field=models.CharField(
                max_length=20,
                blank=True,
                default='',
                verbose_name='Teléfono',
            ),
        ),
    ]
