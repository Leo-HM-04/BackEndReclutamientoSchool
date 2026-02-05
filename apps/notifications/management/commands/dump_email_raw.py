from django.core.management.base import BaseCommand
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from apps.notifications.models import NotificationTemplate
import base64
from email.mime.image import MIMEImage
from apps.notifications.logo_data import BAUSEN_LOGO_BASE64

class Command(BaseCommand):
    help = "Render a template and dump the raw email MIME to a file for inspection"

    def add_arguments(self, parser):
        parser.add_argument('--template', required=True, help='Name of the notification template')
        parser.add_argument('--out', required=False, default='/tmp/email_debug.eml', help='Output file path in container')

    def handle(self, *args, **options):
        name = options.get('template')
        out = options.get('out')

        try:
            tpl = NotificationTemplate.objects.get(name=name, is_active=True)
        except NotificationTemplate.DoesNotExist:
            self.stderr.write(self.style.ERROR(f"Template '{name}' not found"))
            return

        context = {
            'user_name': 'Debug User',
            'contact_name': 'Contacto Debug',
            'site_name': getattr(settings, 'SITE_NAME', 'PReclutamiento'),
            'site_url': getattr(settings, 'SITE_URL', 'http://localhost'),
            'support_email': getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
            'year': 2026,
            'bausen_logo_cid': 'bausen_logo'
        }

        subject = tpl.render_email_subject(context) or tpl.title
        html_body = tpl.render_email_body_html(context)
        text_body = tpl.render_email_body_text(context) or tpl.title

        from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com')
        to = ['debug@example.com']

        msg = EmailMultiAlternatives(subject=subject, body=text_body, from_email=from_email, to=to)
        if html_body:
            msg.attach_alternative(html_body, 'text/html')
            # attach logo
            try:
                if BAUSEN_LOGO_BASE64 and BAUSEN_LOGO_BASE64.startswith('data:image'):
                    header, b64data = BAUSEN_LOGO_BASE64.split(',', 1)
                    img_data = base64.b64decode(b64data)
                    img = MIMEImage(img_data)
                    img.add_header('Content-ID', '<bausen_logo>')
                    img.add_header('Content-Disposition', 'inline; filename="bausen.png"')
                    msg.attach(img)
            except Exception as e:
                self.stderr.write(self.style.ERROR(f"Error attaching logo: {e}"))

        # Dump raw
        try:
            with open(out, 'wb') as f:
                f.write(msg.message().as_bytes())
            self.stdout.write(self.style.SUCCESS(f"Wrote raw email to {out}"))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"Error writing file: {e}"))
