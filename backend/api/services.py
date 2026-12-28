import base64
import json
import logging
import re
import secrets
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import (
    CustomerProfile,
    FooterService,
    InquiryEmailTemplate,
    InquiryTypeOption,
    Neighborhood,
    NotificationLog,
    SiteSettings,
    SiteStat,
)

logger = logging.getLogger(__name__)


DEFAULT_STATS = [
    {'value': '500+', 'label': 'Properties Sold', 'icon': 'BUILDING', 'sort_order': 1},
    {'value': '1000+', 'label': 'Happy Clients', 'icon': 'USERS', 'sort_order': 2},
    {'value': '15+', 'label': 'Years Experience', 'icon': 'AWARD', 'sort_order': 3},
    {'value': '98%', 'label': 'Client Satisfaction', 'icon': 'TRENDING', 'sort_order': 4},
]

DEFAULT_NEIGHBORHOODS = [
    {
        'name': 'Downtown',
        'description': 'Urban living at its finest with restaurants, shops, and nightlife',
        'image_fallback_url': '/static/api/images/neighborhoods/downtown.jpg',
        'sort_order': 1,
    },
    {
        'name': 'Beachfront',
        'description': 'Luxurious coastal properties with stunning ocean views',
        'image_fallback_url': '/static/api/images/neighborhoods/beachfront.jpg',
        'sort_order': 2,
    },
    {
        'name': 'Suburban',
        'description': 'Family-friendly neighborhoods with excellent schools',
        'image_fallback_url': '/static/api/images/neighborhoods/suburban.jpg',
        'sort_order': 3,
    },
    {
        'name': 'Mountain View',
        'description': 'Peaceful retreats with breathtaking natural surroundings',
        'image_fallback_url': '/static/api/images/neighborhoods/mountain-view.jpg',
        'sort_order': 4,
    },
]

DEFAULT_FOOTER_SERVICES = [
    {
        'title': 'Property Sales',
        'slug': 'property-sales',
        'description': 'End-to-end representation for luxury villas, penthouses, apartments, and family homes. From valuation and marketing to negotiation and closing, our specialists maximize value at every step.',
        'highlights': [
            'Targeted buyer matching and staging guidance',
            'Transparent pricing and comparative market valuation',
            'Full contract negotiation through closing',
        ],
        'action_type': 'FILTER_SALE',
        'default_inquiry_type': 'BUY',
        'sort_order': 1,
    },
    {
        'title': 'Property Rentals',
        'slug': 'property-rentals',
        'description': 'Curated residential and prime commercial rental spaces with flexible lease terms, verified listings, and fast tour scheduling.',
        'highlights': [
            'Verified residential and commercial rental inventory',
            'Streamlined tour booking and lease coordination',
            'Dedicated landlord and tenant support',
        ],
        'action_type': 'FILTER_RENT',
        'default_inquiry_type': 'RENT',
        'sort_order': 2,
    },
    {
        'title': 'Property Management',
        'slug': 'property-management',
        'description': 'Comprehensive asset stewardship including tenant screening, preventive maintenance coordination, rent collection, and transparent owner reporting.',
        'highlights': [
            'Routine inspections and vetted vendor maintenance',
            'Tenant onboarding and lease renewal management',
            'Monthly financial and occupancy updates',
        ],
        'action_type': 'MODAL',
        'default_inquiry_type': 'SELL',
        'sort_order': 3,
    },
    {
        'title': 'Real Estate Consultation',
        'slug': 'real-estate-consultation',
        'description': 'One-on-one advisory sessions with our senior agents covering portfolio strategy, financing readiness, neighborhood selection, and investment timing.',
        'highlights': [
            'Personalized buyer, seller, and investor roadmaps',
            'Neighborhood lifestyle and school-zone insights',
            'Direct access to senior specialists across markets',
        ],
        'action_type': 'MODAL',
        'default_inquiry_type': 'SCHEDULE_TOUR',
        'sort_order': 4,
    },
    {
        'title': 'Market Analysis',
        'slug': 'market-analysis',
        'description': 'Data-backed neighborhood valuations, price-per-square-foot benchmarks, rental yield projections, and demand trends tailored to your target property.',
        'highlights': [
            'Neighborhood price trends and comparable sales',
            'Commercial and residential ROI assessments',
            'Custom property valuation before listing or bidding',
        ],
        'action_type': 'MODAL',
        'default_inquiry_type': 'SELL',
        'sort_order': 5,
    },
]


def get_site_settings():
    """Return the CMS singleton and seed starter content if missing."""
    site_settings = SiteSettings.get_solo()
    dirty_fields = []

    if not site_settings.why_choose_us_points:
        site_settings.why_choose_us_points = [
            'Expert Market Knowledge',
            'Personalized Service',
            'Fast Response Times',
            'Proven Track Record',
        ]
        dirty_fields.append('why_choose_us_points')

    if not site_settings.footer_services:
        site_settings.footer_services = [service['title'] for service in DEFAULT_FOOTER_SERVICES]
        dirty_fields.append('footer_services')

    if not site_settings.hero_image_fallback_url:
        site_settings.hero_image_fallback_url = '/static/api/images/hero.jpg'
        dirty_fields.append('hero_image_fallback_url')

    if dirty_fields:
        site_settings.save(update_fields=dirty_fields)

    if not SiteStat.objects.exists():
        SiteStat.objects.bulk_create(SiteStat(**stat) for stat in DEFAULT_STATS)

    if not Neighborhood.objects.exists():
        Neighborhood.objects.bulk_create(Neighborhood(**neighborhood) for neighborhood in DEFAULT_NEIGHBORHOODS)

    if not FooterService.objects.exists():
        FooterService.objects.bulk_create(FooterService(**service) for service in DEFAULT_FOOTER_SERVICES)

    return site_settings


def validate_mobile_number(phone):
    """Validate and normalize a mobile phone number (7-15 digits)."""
    cleaned = (phone or '').strip()
    digits = re.sub(r'\D', '', cleaned)
    if len(digits) < 7 or len(digits) > 15:
        return None
    return cleaned


def upsert_customer_profile(*, full_name, email, mobile_number, user=None, is_registered_account=None):
    """Ensure a registered customer profile exists with email and mobile number."""
    normalized_email = (email or '').strip().lower()
    cleaned_name = (full_name or '').strip()
    cleaned_phone = (mobile_number or '').strip()

    defaults = {
        'full_name': cleaned_name,
        'mobile_number': cleaned_phone,
        'email_updates_enabled': True,
        'sms_updates_enabled': True,
    }
    if user is not None:
        defaults['user'] = user
    if is_registered_account is not None:
        defaults['is_registered_account'] = is_registered_account

    profile, created = CustomerProfile.objects.get_or_create(
        email=normalized_email,
        defaults=defaults,
    )
    if not created:
        update_fields = []
        if cleaned_name and profile.full_name != cleaned_name:
            profile.full_name = cleaned_name
            update_fields.append('full_name')
        if cleaned_phone and profile.mobile_number != cleaned_phone:
            profile.mobile_number = cleaned_phone
            update_fields.append('mobile_number')
        if user is not None and profile.user_id != user.id:
            profile.user = user
            update_fields.append('user')
        if is_registered_account and not profile.is_registered_account:
            profile.is_registered_account = True
            update_fields.append('is_registered_account')
        if update_fields:
            profile.save(update_fields=update_fields + ['updated_at'])
    return profile


def generate_auth_token(profile):
    """Create and persist a fresh API token for a registered customer."""
    profile.auth_token = secrets.token_urlsafe(32)
    profile.is_registered_account = True
    profile.save(update_fields=['auth_token', 'is_registered_account', 'updated_at'])
    return profile.auth_token


class _TemplateContext(dict):
    """Leave unknown placeholders intact so a typo never stops an update."""

    def __missing__(self, key):
        return '{' + key + '}'


def _inquiry_type_label(inquiry):
    option = InquiryTypeOption.objects.filter(code=inquiry.inquiry_type).only('label').first()
    return option.label if option else inquiry.get_inquiry_type_display()


def _render_text(template_text, context):
    try:
        return template_text.format_map(context)
    except (IndexError, KeyError, ValueError):
        logger.exception('Invalid placeholder formatting in notification template.')
        return None


def normalize_e164_phone(phone):
    """Format local 10-digit or international numbers into E.164 (+<country><digits>) for SMS gateways."""
    cleaned = (phone or '').strip()
    digits = re.sub(r'\D', '', cleaned)
    if not digits:
        return ''
    if cleaned.startswith('+'):
        return f'+{digits}'
    configured_cc = (getattr(settings, 'DEFAULT_PHONE_COUNTRY_CODE', '') or '').strip()
    if len(digits) == 10:
        if configured_cc:
            prefix = configured_cc if configured_cc.startswith('+') else f'+{configured_cc}'
            return f'{prefix}{digits}'
        # 10-digit mobile numbers starting with 6-9 are standard Indian mobiles (+91); others default to +1
        return f'+91{digits}' if digits[0] in {'6', '7', '8', '9'} else f'+1{digits}'
    return f'+{digits}'


def is_live_email_configured():
    if getattr(settings, 'BREVO_API_KEY', ''):
        return True
    backend = (getattr(settings, 'EMAIL_BACKEND', '') or '').lower()
    if 'smtp' in backend:
        return bool(getattr(settings, 'EMAIL_HOST', '') and getattr(settings, 'EMAIL_HOST_USER', ''))
    return 'console' not in backend and 'locmem' not in backend


def is_live_sms_configured():
    backend = (getattr(settings, 'SMS_BACKEND', '') or '').strip().lower()
    if backend == 'twilio' or (
        getattr(settings, 'TWILIO_ACCOUNT_SID', '')
        and getattr(settings, 'TWILIO_AUTH_TOKEN', '')
        and getattr(settings, 'TWILIO_FROM_NUMBER', '')
    ):
        return True
    if backend == 'brevo' or getattr(settings, 'BREVO_API_KEY', ''):
        return True
    if backend == 'webhook' and getattr(settings, 'SMS_WEBHOOK_URL', ''):
        return True
    return False


def send_email_notification(recipient_email, subject, message, *, customer=None, inquiry=None):
    """Send an email and record the delivery outcome in NotificationLog."""
    if not recipient_email:
        return {'sent': False, 'status': 'FAILED', 'error': 'Missing recipient email.'}

    backend_name = getattr(settings, 'EMAIL_BACKEND', '')
    provider_name = 'django-smtp' if 'smtp' in backend_name.lower() else backend_name.rsplit('.', 1)[-1]

    try:
        sent = bool(send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [recipient_email], fail_silently=False))
        status_value = 'SIMULATED' if ('console' in backend_name.lower()) else ('SENT' if sent else 'FAILED')
        NotificationLog.objects.create(
            customer=customer,
            inquiry=inquiry,
            channel='EMAIL',
            recipient=recipient_email,
            subject=subject[:255],
            message=message,
            status=status_value,
            provider=provider_name,
        )
        if sent and inquiry is not None:
            inquiry.last_stage_email_sent_at = timezone.now()
            inquiry.save(update_fields=['last_stage_email_sent_at'])
        return {'sent': sent, 'status': status_value, 'error': ''}
    except Exception as exc:
        logger.exception('Could not send email notification to %s.', recipient_email)
        NotificationLog.objects.create(
            customer=customer,
            inquiry=inquiry,
            channel='EMAIL',
            recipient=recipient_email,
            subject=subject[:255],
            message=message,
            status='FAILED',
            provider=provider_name,
            error_message=str(exc),
        )
        return {'sent': False, 'status': 'FAILED', 'error': str(exc)}


def send_mobile_sms(recipient_phone, message, *, customer=None, inquiry=None):
    """Send a mobile SMS via Twilio, Brevo, Webhook, or Console backend and record NotificationLog."""
    cleaned_phone = (recipient_phone or '').strip()
    if not cleaned_phone:
        return {'sent': False, 'status': 'FAILED', 'error': 'Missing recipient mobile number.'}

    backend = (getattr(settings, 'SMS_BACKEND', 'console') or 'console').strip().lower()
    twilio_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', '')
    twilio_token = getattr(settings, 'TWILIO_AUTH_TOKEN', '')
    twilio_from = getattr(settings, 'TWILIO_FROM_NUMBER', '')
    brevo_key = getattr(settings, 'BREVO_API_KEY', '')
    brevo_sender = getattr(settings, 'BREVO_SMS_SENDER', 'NeloEstates')
    webhook_url = getattr(settings, 'SMS_WEBHOOK_URL', '')

    status_value = 'SIMULATED'
    provider = 'console-sms'
    error_message = ''
    delivered = True

    try:
        if backend == 'twilio' or (twilio_sid and twilio_token and twilio_from):
            provider = 'twilio'
            e164_phone = normalize_e164_phone(cleaned_phone)
            url = f'https://api.twilio.com/2010-04-01/Accounts/{twilio_sid}/Messages.json'
            payload = urllib.parse.urlencode({
                'To': e164_phone,
                'From': twilio_from,
                'Body': message,
            }).encode('utf-8')
            auth_bytes = base64.b64encode(f'{twilio_sid}:{twilio_token}'.encode('utf-8')).decode('ascii')
            req = urllib.request.Request(
                url,
                data=payload,
                headers={'Authorization': f'Basic {auth_bytes}'},
                method='POST',
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                if 200 <= resp.status < 300:
                    status_value = 'SENT'
                else:
                    status_value = 'FAILED'
                    delivered = False
                    error_message = f'Twilio HTTP {resp.status}'
        elif backend == 'brevo' or brevo_key:
            provider = 'brevo-sms'
            e164_phone = normalize_e164_phone(cleaned_phone)
            payload = json.dumps({
                'sender': (brevo_sender or 'NeloEstates')[:11],
                'recipient': e164_phone,
                'content': message[:160],
                'type': 'transactional',
            }).encode('utf-8')
            req = urllib.request.Request(
                'https://api.brevo.com/v3/transactionalSMS/sms',
                data=payload,
                headers={
                    'api-key': brevo_key,
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                },
                method='POST',
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                if 200 <= resp.status < 300:
                    status_value = 'SENT'
                else:
                    status_value = 'FAILED'
                    delivered = False
                    error_message = f'Brevo SMS HTTP {resp.status}'
        elif backend == 'webhook' and webhook_url:
            provider = 'webhook-sms'
            payload = json.dumps({
                'to': cleaned_phone,
                'message': message,
                'inquiry_id': inquiry.pk if inquiry else None,
            }).encode('utf-8')
            req = urllib.request.Request(
                webhook_url,
                data=payload,
                headers={'Content-Type': 'application/json'},
                method='POST',
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                if 200 <= resp.status < 300:
                    status_value = 'SENT'
                else:
                    status_value = 'FAILED'
                    delivered = False
                    error_message = f'Webhook HTTP {resp.status}'
        else:
            logger.info('[MOBILE SMS UPDATE -> %s]: %s', cleaned_phone, message)
            print(f'[MOBILE SMS UPDATE -> {cleaned_phone}] {message}')
            status_value = 'SIMULATED'
            delivered = True
    except urllib.error.HTTPError as exc:
        detail = ''
        try:
            detail = exc.read().decode('utf-8', 'replace')[:400]
        except Exception:
            pass
        logger.exception('HTTP error sending SMS notification to %s: %s', cleaned_phone, detail)
        status_value = 'FAILED'
        delivered = False
        error_message = f'HTTP {exc.code}: {detail}' if detail else str(exc)
    except (urllib.error.URLError, Exception) as exc:
        logger.exception('Failed sending SMS notification to %s.', cleaned_phone)
        status_value = 'FAILED'
        delivered = False
        error_message = str(exc)

    NotificationLog.objects.create(
        customer=customer,
        inquiry=inquiry,
        channel='SMS',
        recipient=cleaned_phone,
        subject='Mobile SMS Update',
        message=message,
        status=status_value,
        provider=provider,
        error_message=error_message,
    )
    if delivered and inquiry is not None:
        inquiry.last_sms_sent_at = timezone.now()
        inquiry.save(update_fields=['last_sms_sent_at'])
    return {'sent': delivered, 'status': status_value, 'error': error_message}


def send_inquiry_notifications(inquiry, *, is_new=False):
    """Send compulsory email and mobile SMS updates for any inquiry option or stage change."""
    company_name = SiteSettings.get_solo().company_name
    property_title = inquiry.property.title if inquiry.property_id else 'your real estate request'
    note = (
        f'\n\nAdditional note from our team:\n{inquiry.stage_note.strip()}'
        if inquiry.stage_note.strip()
        else ''
    )
    option_label = _inquiry_type_label(inquiry)
    context = _TemplateContext(
        customer_name=inquiry.full_name,
        customer_email=inquiry.email,
        customer_phone=inquiry.phone,
        company_name=company_name,
        property_title=property_title,
        inquiry_type_label=option_label,
        stage_label=inquiry.get_stage_display(),
        note=note,
    )

    subject = None
    email_body = None
    sms_body = None

    if is_new:
        option = InquiryTypeOption.objects.filter(code=inquiry.inquiry_type).first()
        if option and option.initial_email_subject and option.initial_email_body:
            subject = _render_text(option.initial_email_subject, context)
            email_body = _render_text(option.initial_email_body, context)
        if option and option.initial_sms_body:
            sms_body = _render_text(option.initial_sms_body, context)

    if not subject or not email_body:
        template = InquiryEmailTemplate.objects.filter(stage=inquiry.stage).first()
        if template:
            subject = _render_text(template.subject, context) or subject
            email_body = _render_text(template.body, context) or email_body
            if not sms_body and template.sms_body:
                sms_body = _render_text(template.sms_body, context)

    if not subject or not email_body:
        subject = f'Update from {company_name}: {context["stage_label"]} ({property_title})'
        email_body = (
            f'Hi {context["customer_name"]},\n\n'
            f'Your {option_label.lower()} request for {property_title} is now: '
            f'{context["stage_label"]}.{note}\n\n'
            f'We will continue sending updates to {inquiry.email} and {inquiry.phone}.\n\n'
            f'{company_name}'
        )

    if not sms_body:
        sms_body = (
            f'{company_name}: Hi {inquiry.full_name}, your "{option_label}" request '
            f'for {property_title} is now "{context["stage_label"]}". '
            f'Check {inquiry.email} for full details.'
        )

    customer = inquiry.customer
    email_res = send_email_notification(
        inquiry.email,
        subject,
        email_body,
        customer=customer,
        inquiry=inquiry,
    )
    sms_res = send_mobile_sms(
        inquiry.phone,
        sms_body,
        customer=customer,
        inquiry=inquiry,
    )
    return {
        'email_sent': email_res['sent'],
        'email_status': email_res['status'],
        'email_error': email_res['error'],
        'sms_sent': sms_res['sent'],
        'sms_status': sms_res['status'],
        'sms_error': sms_res['error'],
    }


def send_inquiry_stage_email(inquiry):
    """Backward-compatible wrapper that dispatches both email and mobile SMS updates."""
    result = send_inquiry_notifications(inquiry, is_new=False)
    return result['email_sent']


def send_registration_notifications(customer):
    """Send compulsory welcome confirmation to both email and mobile number upon registration."""
    company_name = SiteSettings.get_solo().company_name
    subject = f'Welcome to {company_name} — Updates Enabled for Email & Mobile'
    email_body = (
        f'Hi {customer.full_name},\n\n'
        f'Welcome to {company_name}! Your account is now registered.\n'
        f'Registered Email: {customer.email}\n'
        f'Registered Mobile: {customer.mobile_number}\n\n'
        f'Whenever you choose Buying, Selling, Renting, Scheduling a Tour, or Booking a Property, '
        f'updates will be delivered to both your email and mobile number.\n\n'
        f'{company_name}'
    )
    sms_body = (
        f'{company_name}: Welcome {customer.full_name}! Your registration is confirmed. '
        f'Email & SMS updates are now active for all property options you select.'
    )
    email_res = send_email_notification(customer.email, subject, email_body, customer=customer)
    sms_res = send_mobile_sms(customer.mobile_number, sms_body, customer=customer)
    return {
        'email_sent': email_res['sent'],
        'email_status': email_res['status'],
        'sms_sent': sms_res['sent'],
        'sms_status': sms_res['status'],
    }


def send_property_sold_notifications(property_obj):
    """Notify every customer who requested info, a tour, or booking for a sold property via email and SMS."""
    inquiries = (
        property_obj.inquiry_set.exclude(email='')
        .select_related('customer')
        .order_by('-created_at')
    )
    seen_emails = set()
    seen_phones = set()
    company_name = SiteSettings.get_solo().company_name
    subject = f'Property update — {property_obj.title} is now sold'
    email_message = (
        f'The property "{property_obj.title}" that you enquired about has now been marked as sold. '
        f'If you would like, the {company_name} team can help you find a similar property.\n\n'
        f'{company_name}'
    )
    sms_message = (
        f'{company_name}: Update — "{property_obj.title}" in {property_obj.city} has been marked as SOLD. '
        f'Reply or visit our AI Assistant to explore similar listings.'
    )

    sent_count = 0
    for inquiry in inquiries:
        email_key = inquiry.email.strip().lower()
        if email_key and email_key not in seen_emails:
            seen_emails.add(email_key)
            res = send_email_notification(
                inquiry.email,
                subject,
                email_message,
                customer=inquiry.customer,
                inquiry=inquiry,
            )
            if res['sent']:
                sent_count += 1

        phone_key = re.sub(r'\D', '', inquiry.phone or '')
        if phone_key and phone_key not in seen_phones:
            seen_phones.add(phone_key)
            send_mobile_sms(
                inquiry.phone,
                sms_message,
                customer=inquiry.customer,
                inquiry=inquiry,
            )

    return sent_count


def send_registered_users_property_alert(property_obj, custom_message=''):
    """Notify all registered users via Email and Mobile SMS about a property listing or update."""
    company_name = SiteSettings.get_solo().company_name
    customers = CustomerProfile.objects.all()
    email_count = 0
    sms_count = 0

    subject = f'{company_name} Property Update — {property_obj.title} ({property_obj.city})'
    note_block = f'\n\n{custom_message.strip()}' if custom_message.strip() else ''
    email_body = (
        f'Hello,\n\n'
        f'{company_name} has a property update for you:\n'
        f'Property: {property_obj.title}\n'
        f'Location: {property_obj.address}\n'
        f'Type: {property_obj.get_property_type_display()} | Status: {property_obj.get_status_display()}\n'
        f'Price: ${property_obj.price:,.0f}{note_block}\n\n'
        f'Visit our site or chat with Nelo AI Property Assistant to schedule a tour or book.\n\n'
        f'{company_name}'
    )
    sms_body = (
        f'{company_name}: {property_obj.title} in {property_obj.city} '
        f'({property_obj.get_status_display()}, ${property_obj.price:,.0f}). '
        f'Visit our website or AI Assistant to book!'
    )

    for customer in customers:
        if customer.email_updates_enabled and customer.email:
            if send_email_notification(customer.email, subject, email_body, customer=customer)['sent']:
                email_count += 1
        if customer.sms_updates_enabled and customer.mobile_number:
            if send_mobile_sms(customer.mobile_number, sms_body, customer=customer)['sent']:
                sms_count += 1

    return {'email_count': email_count, 'sms_count': sms_count}
