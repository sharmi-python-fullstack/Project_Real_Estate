from django.core import mail
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from .models import Inquiry, Property
from .services import send_property_sold_notifications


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

    def test_site_endpoint_returns_editable_content(self):
        response = self.client.get('/api/site/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['company_name'], 'Nelo Real Estates')
        self.assertEqual(len(response.data['stats']), 4)
        self.assertEqual(len(response.data['neighborhoods']), 4)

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
