from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from .models import Notification
from django.utils import timezone

User = get_user_model()

class NotificationAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(email='user@example.com', password='testpass')
        self.other = User.objects.create_user(email='other@example.com', password='testpass')
        self.notification = Notification.objects.create(
            recipient=self.user,
            title='Test Notification',
            message='Hello world',
            status='sent'
        )

    def test_unread_endpoint_returns_unread_only(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.get('/api/notifications/unread/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(any(item['id'] == self.notification.id for item in data))

    def test_mark_as_read_and_unread(self):
        self.client.force_authenticate(user=self.user)

        # Mark as read
        resp = self.client.post(f'/api/notifications/{self.notification.id}/mark_as_read/')
        self.assertEqual(resp.status_code, 200)
        n = Notification.objects.get(id=self.notification.id)
        self.assertIsNotNone(n.read_at)
        self.assertEqual(n.status, 'read')

        # Mark as unread
        resp = self.client.post(f'/api/notifications/{self.notification.id}/mark_as_unread/')
        self.assertEqual(resp.status_code, 200)
        n.refresh_from_db()
        self.assertIsNone(n.read_at)
        self.assertEqual(n.status, 'sent')

    def test_mark_all_as_read_and_clear_read(self):
        self.client.force_authenticate(user=self.user)
        # Create another unread notification
        Notification.objects.create(recipient=self.user, title='T2', message='M2', status='sent')

        # Mark all as read
        resp = self.client.post('/api/notifications/mark_all_as_read/')
        self.assertEqual(resp.status_code, 200)
        marked = Notification.objects.filter(recipient=self.user, read_at__isnull=False).count()
        self.assertEqual(marked, 2)

        # Clear read notifications
        resp = self.client.delete('/api/notifications/clear_read/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        # Expect that deleted count equals previously read
        self.assertEqual(data.get('deleted'), 2)
        remaining = Notification.objects.filter(recipient=self.user).count()
        self.assertEqual(remaining, 0)

    def test_dashboard_creates_alert_notifications(self):
        # Crear un usuario director y un cliente + perfil pendiente
        director = User.objects.create_user(email='director@example.com', password='pass', role=User.DIRECTOR)
        client = None
        from apps.clients.models import Client
        client = Client.objects.create(
            company_name='TestCo',
            rfc='RFC1234567890A',
            industry='Tech',
            contact_name='Test Contact',
            contact_email='contact@testco.com',
            contact_phone='555-0000',
            contact_position='HR',
            address_street='Street 1',
            address_city='City',
            address_state='State',
            address_zip='12345',
            address_country='Mexico'
        )

        from apps.profiles.models import Profile
        Profile.objects.create(
            client=client,
            position_title='Dev',
            position_description='Developer',
            location_city='City',
            location_state='State',
            salary_min=10000.00,
            salary_max=20000.00,
            education_level='Bachiller',
            years_experience=2,
            status=Profile.STATUS_PENDING
        )

        self.client.force_authenticate(user=director)
        resp = self.client.get('/api/director/dashboard/')
        self.assertEqual(resp.status_code, 200)

        # Verificar que se creó la notificación para el director
        notif_exists = Notification.objects.filter(recipient=director, title__icontains='Perfiles pendientes').exists()
        self.assertTrue(notif_exists)

    def test_emails_include_bausen_logo(self):
        # Verificar que las plantillas emails incluyen el logo Bausen por data URI
        from django.template.loader import render_to_string
        from .services import EmailTemplateService
        from .models import NotificationTemplate

        base_ctx = EmailTemplateService.get_base_context()
        html = render_to_string('notifications/emails/base_email.html', base_ctx)
        self.assertIn('cid:bausen_logo', html)

        # Además, asegurarse que render_email_body_html añade el contexto base automáticamente
        tpl = NotificationTemplate.objects.create(
            name='test_with_logo',
            title='Test',
            email_subject='Subject',
            email_body_html='<div><img src="cid:{{ bausen_logo_cid }}" /></div>',
            is_active=True
        )
        rendered = tpl.render_email_body_html({})
        self.assertIn('cid:bausen_logo', rendered)
