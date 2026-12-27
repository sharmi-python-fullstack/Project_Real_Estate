from django.db import migrations

from api.models import (
    DEFAULT_COOKIE_POLICY,
    DEFAULT_OUT_OF_SCOPE_MESSAGE,
    DEFAULT_PRIVACY_POLICY,
    DEFAULT_TERMS_OF_SERVICE,
)


def seed_complete_assets_and_content(apps, schema_editor):
    Property = apps.get_model('api', 'Property')
    PropertyImage = apps.get_model('api', 'PropertyImage')
    Agent = apps.get_model('api', 'Agent')
    Testimonial = apps.get_model('api', 'Testimonial')
    Neighborhood = apps.get_model('api', 'Neighborhood')
    SiteSettings = apps.get_model('api', 'SiteSettings')
    FooterService = apps.get_model('api', 'FooterService')
    InquiryTypeOption = apps.get_model('api', 'InquiryTypeOption')
    InquiryEmailTemplate = apps.get_model('api', 'InquiryEmailTemplate')
    WebsiteContent = apps.get_model('api', 'WebsiteContent')

    property_images = {
        'luxury-beachfront-villa': '/static/api/images/properties/luxury-beachfront-villa.jpg',
        'modern-downtown-loft': '/static/api/images/properties/modern-downtown-loft.svg',
        'spacious-family-home': '/static/api/images/properties/spacious-family-home.jpg',
        'prime-commercial-space': '/static/api/images/properties/prime-commercial-space.jpg',
        'cozy-mountain-retreat': '/static/api/images/properties/cozy-mountain-retreat.jpg',
        'elegant-penthouse-suite': '/static/api/images/properties/elegant-penthouse-suite.jpg',
    }
    for slug, img_url in property_images.items():
        prop = Property.objects.filter(slug=slug).first()
        if prop:
            if not prop.cover_image_fallback_url:
                prop.cover_image_fallback_url = img_url
                prop.save(update_fields=['cover_image_fallback_url'])
            if not prop.images.exists():
                PropertyImage.objects.create(
                    property=prop,
                    image_fallback_url=img_url,
                    caption=f'{prop.title} — Primary View',
                )
                PropertyImage.objects.create(
                    property=prop,
                    image_fallback_url='/static/api/images/hero.jpg',
                    caption=f'{prop.title} — Architectural Showcase',
                )

    agent_photos = {
        'sarah.johnson@realestate.com': ('/static/api/images/agents/sarah-johnson.svg', 1),
        'michael.chen@realestate.com': ('/static/api/images/agents/michael-chen.svg', 2),
        'emily.rodriguez@realestate.com': ('/static/api/images/agents/emily-rodriguez.svg', 3),
        'david.thompson@realestate.com': ('/static/api/images/agents/david-thompson.svg', 4),
    }
    for email, (photo_url, sort_order) in agent_photos.items():
        agent = Agent.objects.filter(email=email).first()
        if agent:
            fields = []
            if not agent.photo_fallback_url:
                agent.photo_fallback_url = photo_url
                fields.append('photo_fallback_url')
            if agent.sort_order == 0:
                agent.sort_order = sort_order
                fields.append('sort_order')
            if fields:
                agent.save(update_fields=fields)

    testimonial_photos = {
        'Robert Wilson': ('/static/api/images/testimonials/robert-wilson.svg', 1),
        'Jennifer Martinez': ('/static/api/images/testimonials/jennifer-martinez.svg', 2),
        'James Anderson': ('/static/api/images/testimonials/james-anderson.svg', 3),
        'Lisa Thompson': ('/static/api/images/testimonials/lisa-thompson.svg', 4),
        'Mark Davis': ('/static/api/images/testimonials/mark-davis.svg', 5),
        'Amanda White': ('/static/api/images/testimonials/amanda-white.svg', 6),
    }
    for client_name, (photo_url, sort_order) in testimonial_photos.items():
        testimonial = Testimonial.objects.filter(client_name=client_name).first()
        if testimonial:
            fields = []
            if not testimonial.photo_fallback_url:
                testimonial.photo_fallback_url = photo_url
                fields.append('photo_fallback_url')
            if testimonial.sort_order == 0:
                testimonial.sort_order = sort_order
                fields.append('sort_order')
            if fields:
                testimonial.save(update_fields=fields)

    neighborhood_images = {
        'Downtown': '/static/api/images/neighborhoods/downtown.svg',
        'Beachfront': '/static/api/images/neighborhoods/beachfront.jpg',
        'Suburban': '/static/api/images/neighborhoods/suburban.jpg',
        'Mountain View': '/static/api/images/neighborhoods/mountain-view.jpg',
    }
    for name, img_url in neighborhood_images.items():
        hood = Neighborhood.objects.filter(name=name).first()
        if hood and (not hood.image_fallback_url or 'images.unsplash.com' in hood.image_fallback_url):
            hood.image_fallback_url = img_url
            hood.save(update_fields=['image_fallback_url'])

    site_settings, _ = SiteSettings.objects.get_or_create(pk=1)
    dirty_site_fields = []
    if not site_settings.hero_image_fallback_url or 'images.unsplash.com' in site_settings.hero_image_fallback_url:
        site_settings.hero_image_fallback_url = '/static/api/images/hero.jpg'
        dirty_site_fields.append('hero_image_fallback_url')
    if not site_settings.logo_image_fallback_url:
        site_settings.logo_image_fallback_url = '/static/api/images/logo.svg'
        dirty_site_fields.append('logo_image_fallback_url')
    if not site_settings.whatsapp_number:
        site_settings.whatsapp_number = '15551234567'
        dirty_site_fields.append('whatsapp_number')
    if site_settings.privacy_policy.strip() in {'', 'Contact us for our privacy policy.'}:
        site_settings.privacy_policy = DEFAULT_PRIVACY_POLICY
        dirty_site_fields.append('privacy_policy')
    if site_settings.terms_of_service.strip() in {'', 'Contact us for our terms of service.'}:
        site_settings.terms_of_service = DEFAULT_TERMS_OF_SERVICE
        dirty_site_fields.append('terms_of_service')
    if site_settings.cookie_policy.strip() in {'', 'This site uses only essential cookies.'}:
        site_settings.cookie_policy = DEFAULT_COOKIE_POLICY
        dirty_site_fields.append('cookie_policy')
    if not site_settings.assistant_out_of_scope_message.strip():
        site_settings.assistant_out_of_scope_message = DEFAULT_OUT_OF_SCOPE_MESSAGE
        dirty_site_fields.append('assistant_out_of_scope_message')
    if 'Tell me a city, property type, or budget' in site_settings.assistant_welcome_text:
        site_settings.assistant_welcome_text = (
            'Ask me about our properties, prices, cities, neighborhoods, agents, services, '
            'or search and book a property directly here.'
        )
        dirty_site_fields.append('assistant_welcome_text')
    if dirty_site_fields:
        site_settings.save(update_fields=dirty_site_fields)

    footer_services = [
        {
            'slug': 'property-sales',
            'title': 'Property Sales',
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
            'slug': 'property-rentals',
            'title': 'Property Rentals',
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
            'slug': 'property-management',
            'title': 'Property Management',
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
            'slug': 'real-estate-consultation',
            'title': 'Real Estate Consultation',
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
            'slug': 'market-analysis',
            'title': 'Market Analysis',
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
    for service in footer_services:
        FooterService.objects.get_or_create(slug=service['slug'], defaults=service)

    option_templates = {
        'BUY': (
            'Buying Inquiry Received - {property_title}',
            'Hi {customer_name},\n\nThank you for choosing {company_name} for {inquiry_type_label} ({property_title}). '
            'Our senior buyer specialist is reviewing your request and will send tailored options and status updates to '
            '{customer_email} and {customer_phone}.\n\n{company_name}',
            '{company_name}: Hi {customer_name}, we received your Buying a Property request for {property_title}. Updates will arrive via Email & SMS.',
        ),
        'SELL': (
            'Selling Consultation Received - {property_title}',
            'Hi {customer_name},\n\nThank you for contacting {company_name} regarding {inquiry_type_label}. '
            'Our valuation team will prepare a market analysis and contact you at {customer_email} and {customer_phone}.\n\n{company_name}',
            '{company_name}: Hi {customer_name}, we received your Selling a Property request. Our team will update you via Email & SMS.',
        ),
        'RENT': (
            'Rental Inquiry Received - {property_title}',
            'Hi {customer_name},\n\nThank you for your {inquiry_type_label} inquiry with {company_name} for {property_title}. '
            'We will send lease availability and viewing times to {customer_email} and {customer_phone}.\n\n{company_name}',
            '{company_name}: Hi {customer_name}, your Renting a Property inquiry for {property_title} is confirmed. Updates sent via Email & SMS.',
        ),
        'SCHEDULE_TOUR': (
            'Tour Request Received - {property_title}',
            'Hi {customer_name},\n\nWe received your tour scheduling request for {property_title}. '
            'An agent from {company_name} will confirm your appointment slot via {customer_email} and {customer_phone}.\n\n{company_name}',
            '{company_name}: Hi {customer_name}, tour request received for {property_title}! We will confirm your slot via Email & SMS.',
        ),
        'BOOK_PROPERTY': (
            'Booking Request Received - {property_title}',
            'Hi {customer_name},\n\nWe received your priority booking request for {property_title}. '
            'Our team at {company_name} is reviewing availability and will send booking confirmation updates to '
            '{customer_email} and {customer_phone}.\n\n{company_name}',
            '{company_name}: Hi {customer_name}, booking request received for {property_title}! Status updates will be sent via Email & SMS.',
        ),
    }
    for code, (subject, body, sms_body) in option_templates.items():
        opt = InquiryTypeOption.objects.filter(code=code).first()
        if opt:
            fields = []
            if not opt.initial_email_subject:
                opt.initial_email_subject = subject
                fields.append('initial_email_subject')
            if not opt.initial_email_body:
                opt.initial_email_body = body
                fields.append('initial_email_body')
            if not opt.initial_sms_body:
                opt.initial_sms_body = sms_body
                fields.append('initial_sms_body')
            if fields:
                opt.save(update_fields=fields)

    stage_sms = {
        'NEW': '{company_name}: Hi {customer_name}, we received your {inquiry_type_label} inquiry for {property_title}.',
        'BUYING': '{company_name}: Hi {customer_name}, your buying inquiry for {property_title} is now in progress.{note}',
        'SELLING': '{company_name}: Hi {customer_name}, your selling inquiry is now in progress.{note}',
        'RENTING': '{company_name}: Hi {customer_name}, your rental inquiry for {property_title} is now in progress.{note}',
        'TOUR_SCHEDULED': '{company_name}: Great news {customer_name}! Your property tour for {property_title} has been scheduled.{note}',
        'BOOKED': '{company_name}: Confirmed {customer_name}! Your booking for {property_title} is now in BOOKED stage.{note}',
        'COMPLETED': '{company_name}: Hi {customer_name}, your inquiry for {property_title} is now COMPLETED. Thank you!',
        'CANCELLED': '{company_name}: Hi {customer_name}, your inquiry for {property_title} has been updated to CANCELLED.',
    }
    for stage, sms_text in stage_sms.items():
        tmpl = InquiryEmailTemplate.objects.filter(stage=stage).first()
        if tmpl and not tmpl.sms_body:
            tmpl.sms_body = sms_text
            tmpl.save(update_fields=['sms_body'])

    additional_content = [
        ('nav-login-label', 'Navbar: sign in button', 'Sign In'),
        ('nav-register-label', 'Navbar: register button', 'Register'),
        ('nav-account-label', 'Navbar: account button', 'My Updates'),
        ('hero-status-for-sale', 'Hero: For Sale option', 'For Sale'),
        ('hero-status-for-rent', 'Hero: For Rent option', 'For Rent'),
        ('hero-status-sold', 'Hero: Sold option', 'Sold'),
        ('hero-type-apartment', 'Hero: Apartment option', 'Apartment'),
        ('hero-type-villa', 'Hero: Villa option', 'Villa'),
        ('hero-type-house', 'Hero: House option', 'House'),
        ('hero-type-commercial', 'Hero: Commercial option', 'Commercial'),
        ('hero-reset-label', 'Hero: reset filters button', 'Show All'),
        ('properties-show-all-label', 'Properties: show all button', 'Show All Properties'),
        ('property-sqft-unit', 'Property card: area unit', 'sqft'),
        ('property-status-for-sale', 'Property status: For Sale', 'For Sale'),
        ('property-status-for-rent', 'Property status: For Rent', 'For Rent'),
        ('property-status-sold', 'Property status: Sold', 'Sold'),
        ('property-book-cta', 'Property modal: book property button', 'Book This Property'),
        ('agents-empty', 'Agents: empty message', 'No agents are listed at this time.'),
        ('testimonials-empty', 'Testimonials: empty message', 'No testimonials available yet.'),
        ('contact-property-label', 'Contact form: property label', 'Property (required for Booking a Property)'),
        ('contact-property-placeholder', 'Contact form: property placeholder', 'Select a property (optional unless booking)'),
        ('contact-sending-label', 'Contact form: sending state', 'Sending...'),
        ('contact-selected-property-prefix', 'Contact form: selected property prefix', 'Selected property:'),
        ('contact-notification-note', 'Contact form: compulsory notification note', 'Compulsory updates are sent to both your Email and Mobile Number for every option you select.'),
        ('footer-rights-text', 'Footer: copyright rights text', 'All rights reserved.'),
        ('footer-phone-prefix', 'Footer: phone prefix', 'Phone:'),
        ('footer-email-prefix', 'Footer: email prefix', 'Email:'),
        ('footer-privacy-label', 'Footer: privacy policy link', 'Privacy Policy'),
        ('footer-terms-label', 'Footer: terms of service link', 'Terms of Service'),
        ('footer-cookie-label', 'Footer: cookie policy link', 'Cookie Policy'),
        ('assistant-input-placeholder', 'Assistant: chat input placeholder', 'Ask about properties, agents, services, or type a city to search & book...'),
        ('assistant-scope-badge', 'Assistant: scope badge text', 'Project-Only AI · Email & SMS Enabled'),
    ]
    start_order = 31
    for offset, (key, label, text) in enumerate(additional_content):
        WebsiteContent.objects.get_or_create(
            key=key,
            defaults={'label': label, 'text': text, 'sort_order': start_order + offset},
        )


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0006_footerservice_alter_agent_options_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_complete_assets_and_content, migrations.RunPython.noop),
    ]
