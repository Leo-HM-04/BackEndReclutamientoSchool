# Generated

from django.db import migrations, models
import uuid


def generate_tokens(apps, schema_editor):
    """Genera tokens únicos para todos los perfiles existentes"""
    Profile = apps.get_model('profiles', 'Profile')
    for profile in Profile.objects.all():
        if not profile.share_token:
            profile.share_token = str(uuid.uuid4())
            profile.save(update_fields=['share_token'])


class Migration(migrations.Migration):

    dependencies = [
        # ✅ CORREGIDO: Dependencia correcta
        ('profiles', '0003_profiledocument_published_platforms'),
    ]

    operations = [
        migrations.AddField(
            model_name='profile',
            name='share_token',
            field=models.CharField(
                blank=True,
                help_text='Token único para compartir el avance públicamente',
                max_length=255,
                null=True,
                unique=True,
                verbose_name='Token de Compartir'
            ),
        ),
        migrations.RunPython(generate_tokens, migrations.RunPython.noop),
    ]