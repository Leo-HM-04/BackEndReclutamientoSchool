from django.core.management.base import BaseCommand
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
import base64
from email.mime.image import MIMEImage
from apps.notifications.models import NotificationTemplate
from apps.notifications.services import EmailTemplateService
from apps.notifications.logo_data import BAUSEN_LOGO_BASE64


class Command(BaseCommand):
    help = "Send all active email notification templates to a single recipient (test)."

    def add_arguments(self, parser):
        parser.add_argument('--to', required=True, help='Recipient email address')

    def handle(self, *args, **options):
        recipient = options.get('to')
        if not recipient:
            self.stderr.write(self.style.ERROR('No recipient provided. Use --to <email>'))
            return

        templates = NotificationTemplate.objects.filter(is_active=True).filter(notification_type__in=['email', 'both'])

        if not templates.exists():
            self.stdout.write(self.style.WARNING('No active email templates found.'))
            return

        sent = 0
        for tpl in templates:
            # Base context (includes bausen logo via EmailTemplateService.get_base_context)
            context = EmailTemplateService.get_base_context()

            # Add some safe sample placeholders to reduce empty spots in templates
            sample_values = {
                'user_name': 'Bech Test',
                'contact_name': 'Contacto Prueba',
                'client_name': 'Cliente Prueba',
                'position_title': 'Posición de Prueba',
                'deadline': '01 de Enero, 2026',
                'profile_url': getattr(settings, 'SITE_URL', 'http://localhost'),
                'dashboard_url': getattr(settings, 'SITE_URL', 'http://localhost'),
                'week_start': '01 de enero',
                'week_end': '07 de enero'
            }
            context.update(sample_values)

            try:
                subject = tpl.render_email_subject(context) or tpl.title
                html_body = tpl.render_email_body_html(context)
                text_body = tpl.render_email_body_text(context) or tpl.title

                from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com')
                bcc = [getattr(settings, 'SYSTEM_BCC_EMAIL', from_email)]

                msg = EmailMultiAlternatives(
                    subject=subject,
                    body=text_body,
                    from_email=from_email,
                    to=[recipient],
                    bcc=bcc
                )
                if html_body:
                    msg.attach_alternative(html_body, 'text/html')

                    # Adjuntar logo inline (CID)
                    try:
                        if BAUSEN_LOGO_BASE64 and BAUSEN_LOGO_BASE64.startswith('data:image'):
                            header, b64data = BAUSEN_LOGO_BASE64.split(',', 1)
                            img_data = base64.b64decode(b64data)
                            img = MIMEImage(img_data)
                            img.add_header('Content-ID', '<bausen_logo>')
                            img.add_header('Content-Disposition', 'inline; filename="bausen.png"')
                            msg.attach(img)
                    except Exception:
                        pass

                msg.send(fail_silently=False)
                self.stdout.write(self.style.SUCCESS(f"Sent template '{tpl.name}' -> {recipient}"))
                sent += 1
            except Exception as e:
                self.stderr.write(self.style.ERROR(f"Error sending '{tpl.name}': {e}"))

        self.stdout.write(self.style.SUCCESS(f"Completed. Sent {sent} emails to {recipient}."))