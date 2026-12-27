from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from .models import CustomerProfile, Inquiry, NotificationLog, Property
from .services import normalize_e164_phone, send_inquiry_stage_email, send_property_sold_notifications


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
            cover_image_fallback_url='/static/api/images/properties/luxury-beachfront-villa.jpg',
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
        self.assertEqual(len(response.data['services']), 5)
        self.assertEqual(response.data['inquiry_types'][0]['label'], 'Buying a Property')
        self.assertEqual(response.data['content']['property-view-details']['text'], 'View Details')
        self.assertIn('Information We Collect', response.data['privacy_policy'])
        self.assertIn('Acceptance of Terms', response.data['terms_of_service'])
        self.assertIn('Cookies', response.data['cookie_policy'])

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
        self.assertTrue(response.data['email_sent'])
        self.assertTrue(response.data['sms_sent'])
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(self.property.title, mail.outbox[0].subject)
        self.assertEqual(NotificationLog.objects.filter(channel='EMAIL').count(), 1)
        self.assertEqual(NotificationLog.objects.filter(channel='SMS').count(), 1)

    def test_every_inquiry_option_sends_email_and_mobile_sms(self):
        options = ['BUY', 'SELL', 'RENT', 'SCHEDULE_TOUR', 'BOOK_PROPERTY']
        for idx, option_code in enumerate(options, start=1):
            mail.outbox.clear()
            response = self.client.post(
                '/api/inquiries/',
                {
                    'full_name': f'User {idx}',
                    'email': f'user{idx}@example.com',
                    'phone': f'+1555000100{idx}',
                    'inquiry_type': option_code,
                    'property': self.property.pk if option_code == 'BOOK_PROPERTY' else None,
                    'message': f'Testing option {option_code}',
                },
                format='json',
            )
            self.assertEqual(response.status_code, 201, msg=response.data)
            self.assertTrue(response.data['email_sent'])
            self.assertTrue(response.data['sms_sent'])
            self.assertEqual(len(mail.outbox), 1)
            self.assertTrue(
                NotificationLog.objects.filter(
                    channel='SMS',
                    recipient=f'+1555000100{idx}',
                ).exists()
            )
            self.assertTrue(
                CustomerProfile.objects.filter(email=f'user{idx}@example.com').exists()
            )

    def test_invalid_mobile_number_is_rejected(self):
        response = self.client.post(
            '/api/inquiries/',
            {
                'full_name': 'Bad Phone',
                'email': 'badphone@example.com',
                'phone': '123',
                'inquiry_type': 'BUY',
                'message': 'Interested in buying.',
            },
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('phone', response.data)

    def test_user_registration_login_and_account_updates(self):
        reg_res = self.client.post(
            '/api/auth/register/',
            {
                'full_name': 'Registered Buyer',
                'email': 'buyer@example.com',
                'mobile_number': '+15551239999',
                'password': 'StrongPassword123',
            },
            format='json',
        )
        self.assertEqual(reg_res.status_code, 201)
        self.assertIn('token', reg_res.data)
        self.assertTrue(reg_res.data['notifications']['email_sent'])
        self.assertTrue(reg_res.data['notifications']['sms_sent'])

        token = reg_res.data['token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        inq_res = self.client.post(
            '/api/inquiries/',
            {
                'full_name': 'Registered Buyer',
                'email': 'buyer@example.com',
                'phone': '+15551239999',
                'inquiry_type': 'SCHEDULE_TOUR',
                'property': self.property.pk,
                'message': 'Tour please.',
                'source': 'AI_CHATBOT',
            },
            format='json',
        )
        self.assertEqual(inq_res.status_code, 201)

        me_res = self.client.get('/api/auth/me/')
        self.assertEqual(me_res.status_code, 200)
        self.assertEqual(me_res.data['user']['email'], 'buyer@example.com')
        self.assertEqual(len(me_res.data['inquiries']), 1)
        self.assertGreaterEqual(len(me_res.data['notifications']), 4)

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
        self.assertIsNotNone(inquiry.last_sms_sent_at)

    def test_admin_stage_change_sends_the_customer_email_and_sms(self):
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
                    'source': inquiry.source,
                    'stage': 'TOUR_SCHEDULED',
                    'stage_note': 'Your viewing slot will be confirmed by phone.',
                    'notifications-TOTAL_FORMS': '0',
                    'notifications-INITIAL_FORMS': '0',
                    'notifications-MIN_NUM_FORMS': '0',
                    'notifications-MAX_NUM_FORMS': '0',
                    '_save': 'Save',
                },
            )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('scheduled', mail.outbox[0].subject.lower())
        self.assertIn('viewing slot', mail.outbox[0].body)
        self.assertEqual(NotificationLog.objects.filter(channel='SMS', inquiry=inquiry).count(), 1)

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
        self.assertEqual(NotificationLog.objects.filter(channel='SMS').count(), 1)

    def test_ai_assistant_project_scope_search_and_booking(self):
        # Project-specific search (Chicago)
        chicago_res = self.client.post('/api/assistant/chat/', {'message': 'Chicago'}, format='json')
        self.assertEqual(chicago_res.status_code, 200)
        self.assertTrue(chicago_res.data['in_scope'])
        self.assertTrue(any(p['city'] == 'Chicago' for p in chicago_res.data['properties']))

        # Agents query
        agents_res = self.client.post('/api/assistant/chat/', {'message': 'Who are your agents?'}, format='json')
        self.assertEqual(agents_res.status_code, 200)
        self.assertTrue(agents_res.data['in_scope'])
        self.assertGreaterEqual(len(agents_res.data['agents']), 4)

        # Booking intent for a specific property
        book_res = self.client.post(
            '/api/assistant/chat/',
            {'message': 'Book Elegant Penthouse Suite'},
            format='json',
        )
        self.assertEqual(book_res.status_code, 200)
        self.assertTrue(book_res.data['in_scope'])
        self.assertEqual(book_res.data['action']['type'], 'OPEN_BOOKING_FORM')
        self.assertEqual(book_res.data['action']['property']['city'], 'Chicago')

        # Off-topic general questions MUST be refused
        for off_topic in [
            'What is the weather in Chicago?',
            'Who is the president of the United States?',
            'What is 25 + 75?',
            'Write a Python function to sort a list',
            'Write Python code for a real estate site',
            'Recommend a good book to read',
            'Tell me a funny joke',
        ]:
            res = self.client.post('/api/assistant/chat/', {'message': off_topic}, format='json')
            self.assertEqual(res.status_code, 200)
            self.assertFalse(res.data['in_scope'], msg=f'Should reject off-topic query: {off_topic}')
            self.assertEqual(res.data['intent'], 'OUT_OF_SCOPE')
            self.assertEqual(res.data['properties'], [])

    def test_root_endpoint_is_accessible(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_phone_e164_normalization(self):
        self.assertEqual(normalize_e164_phone('9087563190'), '+919087563190')
        self.assertEqual(normalize_e164_phone('+1 (555) 123-4567'), '+15551234567')

    def test_admin_bulk_action_updates_every_stage_and_notifies(self):
        inquiry = Inquiry.objects.create(
            full_name='Bulk Stage User',
            email='bulk@example.com',
            phone='9087563190',
            inquiry_type='BOOK_PROPERTY',
            property=self.property,
            message='Booking please.',
        )
        self.client.force_login(self.staff_user)

        for stage_code, _ in Inquiry.STAGE_CHOICES:
            mail.outbox.clear()
            res = self.client.post(
                reverse('admin:api_inquiry_changelist'),
                {
                    'action': f'set_stage_{stage_code.lower()}',
                    '_selected_action': [str(inquiry.pk)],
                },
            )
            self.assertEqual(res.status_code, 302)
            inquiry.refresh_from_db()
            self.assertEqual(inquiry.stage, stage_code)
            self.assertEqual(len(mail.outbox), 1)

    def test_frontend_customer_and_staff_stage_update_apis(self):
        reg = self.client.post(
            '/api/auth/register/',
            {
                'full_name': 'Stage Customer',
                'email': 'stagecust@example.com',
                'mobile_number': '9087563190',
                'password': 'Password123',
            },
            format='json',
        )
        token = reg.data['token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        inq_res = self.client.post(
            '/api/inquiries/',
            {
                'full_name': 'Stage Customer',
                'email': 'stagecust@example.com',
                'phone': '9087563190',
                'inquiry_type': 'BOOK_PROPERTY',
                'property': self.property.pk,
                'message': 'Reserve villa.',
            },
            format='json',
        )
        inq_id = inq_res.data['data']['id']

        for stage_code, _ in Inquiry.STAGE_CHOICES:
            mail.outbox.clear()
            upd = self.client.patch(
                f'/api/inquiries/{inq_id}/stage/',
                {'stage': stage_code, 'stage_note': f'Note for {stage_code}'},
                format='json',
            )
            self.assertEqual(upd.status_code, 200)
            self.assertEqual(upd.data['data']['stage'], stage_code)
            self.assertEqual(len(mail.outbox), 1)

        # Non-staff user cannot access staff inquiry list
        forbidden = self.client.get('/api/staff/inquiries/')
        self.assertEqual(forbidden.status_code, 403)

        # Staff user signs in by username and updates inquiry stage
        self.client.credentials()
        staff_login = self.client.post(
            '/api/auth/login/',
            {'email': 'admin', 'password': 'secure-admin-password'},
            format='json',
        )
        self.assertEqual(staff_login.status_code, 200)
        self.assertTrue(staff_login.data['user']['is_staff'])
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {staff_login.data["token"]}')

        staff_list = self.client.get('/api/staff/inquiries/')
        self.assertEqual(staff_list.status_code, 200)
        self.assertGreaterEqual(len(staff_list.data['inquiries']), 1)

        mail.outbox.clear()
        staff_upd = self.client.patch(
            f'/api/staff/inquiries/{inq_id}/stage/',
            {'stage': 'COMPLETED', 'stage_note': 'All closed'},
            format='json',
        )
        self.assertEqual(staff_upd.status_code, 200)
        self.assertEqual(staff_upd.data['data']['stage'], 'COMPLETED')
        self.assertEqual(len(mail.outbox), 1)
