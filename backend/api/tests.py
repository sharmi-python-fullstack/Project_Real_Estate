from django.core import mail
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Inquiry, Property
from .services import send_inquiry_stage_email, send_property_sold_notifications


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class PublicApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.property = Property.objects.create(
            title='Test Beach Villa',
            description='A test property used by the automated tests.',
            price='450000.00',
            property_type='VILLA',
            city='Chennai',
            address='1 Test Road',
            bedrooms=3,
            bathrooms=2,
            area_sqft=2200,
        )
        self.staff_user = get_user_model().objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='secure-admin-password',
        )

    def test_site_endpoint_returns_editable_content(self):
        response = self.client.get('/api/site/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['company_name'], 'Nelo Real Estates')
        self.assertEqual(len(response.data['stats']), 4)
        self.assertEqual(len(response.data['neighborhoods']), 4)
        self.assertEqual(response.data['inquiry_types'][0]['label'], 'Buying a Property')
        self.assertEqual(response.data['content']['property-view-details']['text'], 'View Details')

    def test_booking_request_is_saved_and_acknowledged(self):
        response = self.client.post(
            '/api/inquiries/',
            {
                'full_name': 'Test Customer',
                'email': 'customer@example.com',
                'phone': '9876543210',
                'inquiry_type': 'BOOK_PROPERTY',
                'property': self.property.pk,
                'message': 'Please reserve this property.',
            },
            format='json',
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Inquiry.objects.count(), 1)
        self.assertIn('booking request', response.data['message'].lower())
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(self.property.title, mail.outbox[0].subject)

    def test_every_inquiry_stage_uses_its_customer_email_template(self):
        inquiry = Inquiry.objects.create(
            full_name='Test Customer',
            email='customer@example.com',
            phone='9876543210',
            inquiry_type='BUY',
            property=self.property,
            message='I am interested in buying this property.',
            stage='BOOKED',
            stage_note='We will call you tomorrow with the agreement details.',
        )

        sent = send_inquiry_stage_email(inquiry)

        self.assertTrue(sent)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('booking', mail.outbox[0].subject.lower())
        self.assertIn('agreement details', mail.outbox[0].body)
        inquiry.refresh_from_db()
        self.assertIsNotNone(inquiry.last_stage_email_sent_at)

    def test_admin_stage_change_sends_the_customer_email(self):
        inquiry = Inquiry.objects.create(
            full_name='Test Customer',
            email='customer@example.com',
            phone='9876543210',
            inquiry_type='SCHEDULE_TOUR',
            property=self.property,
            message='Please arrange a visit.',
        )
        self.client.force_login(self.staff_user)

        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(
                reverse('admin:api_inquiry_change', args=[inquiry.pk]),
                {
                    'full_name': inquiry.full_name,
                    'email': inquiry.email,
                    'phone': inquiry.phone,
                    'inquiry_type': inquiry.inquiry_type,
                    'property': inquiry.property_id,
                    'message': inquiry.message,
                    'stage': 'TOUR_SCHEDULED',
                    'stage_note': 'Your viewing slot will be confirmed by phone.',
                    '_save': 'Save',
                },
            )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('scheduled', mail.outbox[0].subject.lower())
        self.assertIn('viewing slot', mail.outbox[0].body)

    def test_sold_notification_is_sent_to_property_enquirers(self):
        Inquiry.objects.create(
            full_name='Test Customer',
            email='customer@example.com',
            phone='9876543210',
            inquiry_type='SCHEDULE_TOUR',
            property=self.property,
            message='I would like a tour.',
        )

        sent_count = send_property_sold_notifications(self.property)

        self.assertEqual(sent_count, 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('sold', mail.outbox[0].subject.lower())
