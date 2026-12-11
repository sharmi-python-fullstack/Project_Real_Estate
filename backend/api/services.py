import logging

from django.conf import settings
from django.core.mail import send_mail

from .models import Neighborhood, SiteSettings, SiteStat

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
        'image_fallback_url': 'https://images.unsplash.com/photo-1480714378408-67cf0d13bc1b?auto=format&fit=crop&w=800&q=80',
        'sort_order': 1,
    },
    {
        'name': 'Beachfront',
        'description': 'Luxurious coastal properties with stunning ocean views',
        'image_fallback_url': 'https://images.unsplash.com/photo-1559827260-dc66d52bef19?auto=format&fit=crop&w=800&q=80',
        'sort_order': 2,
    },
    {
        'name': 'Suburban',
        'description': 'Family-friendly neighborhoods with excellent schools',
        'image_fallback_url': 'https://images.unsplash.com/photo-1560518883-ce09059eeffa?auto=format&fit=crop&w=800&q=80',
        'sort_order': 3,
    },
    {
        'name': 'Mountain View',
        'description': 'Peaceful retreats with breathtaking natural surroundings',
        'image_fallback_url': 'https://images.unsplash.com/photo-1512917774080-9991f1c4c750?auto=format&fit=crop&w=800&q=80',
        'sort_order': 4,
    },
]


def get_site_settings():
    """Return the CMS singleton and seed the editable starter content once."""
    site_settings = SiteSettings.get_solo()

    if not site_settings.why_choose_us_points:
        site_settings.why_choose_us_points = [
            'Expert Market Knowledge',
            'Personalized Service',
            'Fast Response Times',
            'Proven Track Record',
        ]
        site_settings.save(update_fields=['why_choose_us_points'])

    if not site_settings.footer_services:
        site_settings.footer_services = [
            'Property Sales',
            'Property Rentals',
            'Property Management',
            'Real Estate Consultation',
            'Market Analysis',
        ]
        site_settings.save(update_fields=['footer_services'])

    if not SiteStat.objects.exists():
        SiteStat.objects.bulk_create(SiteStat(**stat) for stat in DEFAULT_STATS)

    if not Neighborhood.objects.exists():
        Neighborhood.objects.bulk_create(Neighborhood(**neighborhood) for neighborhood in DEFAULT_NEIGHBORHOODS)

    return site_settings


def send_booking_confirmation(inquiry):
    """Email a booking acknowledgement without blocking a saved inquiry on mail failure."""
    if inquiry.inquiry_type != 'BOOK_PROPERTY' or not inquiry.property_id:
        return False

    subject = f'Booking request received — {inquiry.property.title}'
    message = (
        f'Hi {inquiry.full_name},\n\n'
        f'We received your booking request for {inquiry.property.title}. '
        'Our team will contact you shortly to confirm the next steps.\n\n'
        'Nelo Real Estates'
    )
    try:
        return bool(send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [inquiry.email], fail_silently=False))
    except Exception:
        logger.exception('Could not send booking confirmation for inquiry %s.', inquiry.pk)
        return False


def send_property_sold_notifications(property_obj):
    """Notify every customer who requested a tour or booking for a sold property."""
    recipient_emails = list(
        property_obj.inquiry_set.exclude(email='').values_list('email', flat=True).distinct()
    )
    if not recipient_emails:
        return 0

    subject = f'Property update — {property_obj.title} is now sold'
    message = (
        f'The property "{property_obj.title}" that you enquired about has now been marked as sold. '
        'If you would like, the Nelo Real Estates team can help you find a similar property.\n\n'
        'Nelo Real Estates'
    )
    sent_count = 0
    for email in recipient_emails:
        try:
            sent_count += send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False)
        except Exception:
            logger.exception('Could not send sold notification for property %s to %s.', property_obj.pk, email)
    return sent_count
