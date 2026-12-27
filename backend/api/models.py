import builtins

from django.conf import settings
from django.db import models
from django.utils.text import slugify


DEFAULT_PRIVACY_POLICY = """Effective Date: December 2026

1. Information We Collect
Nelo Real Estates ("we", "our", "us") collects personal contact information that you voluntarily provide when registering an account, submitting property inquiries, booking a property, scheduling a tour, or interacting with Nelo AI Property Assistant. This includes your full name, email address, mobile phone number, preferred inquiry category (Buying, Selling, Renting, Scheduling a Tour, or Booking a Property), property preferences, and inquiry messages.

2. How We Use Your Information
We use your information strictly to deliver real estate services:
- Matching you with available properties, neighborhoods, and licensed real estate agents.
- Processing your buying, selling, renting, tour scheduling, and property booking requests.
- Sending compulsory status and confirmation notifications to your registered email address and mobile phone number whenever you select an inquiry option, book a property, or when an agent updates your inquiry stage or property availability.
- Responding to project-specific questions through our AI Property Assistant.

3. Sharing & Confidentiality
We never sell or rent your personal data to third-party marketers. Your inquiry details are shared solely with authorized Nelo Real Estates agents assigned to assist with your request and essential transactional email/SMS delivery providers used to send your updates.

4. Data Retention & Security
We store registered customer records and notification logs securely and retain them only as long as necessary to support your real estate inquiries and comply with legal obligations. You may request corrections or deletion of your registered contact details at any time.

5. Contact Privacy Team
For privacy questions or data requests, contact us at info@nelorealestates.com, call +1 (555) 123-4567, or write to 123 Real Estate Avenue, Suite 100, New York, NY 10001."""

DEFAULT_TERMS_OF_SERVICE = """Effective Date: December 2026

1. Acceptance of Terms
By accessing or using the Nelo Real Estates website, registered user portal, AI Property Assistant, or inquiry and booking forms, you agree to be bound by these Terms of Service.

2. Scope of Real Estate Services
Nelo Real Estates provides property listings, property sales, property rentals, property management, real estate consultations, and market analysis. Property details, pricing, square footage, availability, and photos are maintained for informational purposes and may be updated by our administration team at any time.

3. Inquiries, Tours & Property Bookings
Submitting a "Buying a Property", "Selling a Property", "Renting a Property", "Scheduling a Tour", or "Booking a Property" request reserves review priority with our team and triggers compulsory email and mobile SMS updates. A property booking request does not constitute a finalized real estate purchase or lease contract until formal legal agreements and verification are completed with a licensed Nelo Real Estates agent.

4. User Registration & Accurate Contact Details
Users registering on the platform or submitting requests agree to provide a valid, active email address and mobile phone number so mandatory booking, tour, and stage-update notifications can be delivered.

5. Nelo AI Property Assistant Usage
Our AI Property Assistant is provided exclusively to answer questions about Nelo Real Estates properties, neighborhoods, agents, services, policies, and to assist with searching and booking listed properties. Misuse, automated scraping, or unrelated off-topic queries are outside the assistant's supported scope.

6. Limitation of Liability & Contact
Nelo Real Estates is not liable for indirect damages arising from temporary service interruptions or third-party carrier delays in email or SMS delivery. Questions regarding these terms may be directed to info@nelorealestates.com or +1 (555) 123-4567."""

DEFAULT_COOKIE_POLICY = """Effective Date: December 2026

1. What Are Cookies & Local Storage?
Cookies and browser storage tokens are small text files stored on your device when you browse our website. They keep the platform fast, secure, and convenient during property searches and account sessions.

2. Types of Cookies & Storage We Use
- Essential Session & Security Cookies: Required for Django administration security, CSRF protection, and safe form submissions.
- Registered User Authentication Storage: When you sign in or register an account, an authentication token is stored locally in your browser so your contact details auto-fill in the Contact Form and AI Property Assistant and so you can track your inquiries and email/SMS notification history.
- Preference Storage: Stores UI preferences such as recent property search filters or legal notice acknowledgements.

3. No Third-Party Advertising Trackers
Nelo Real Estates does not sell your browsing activity or deploy third-party behavioral advertising cookies on this site.

4. Managing Your Preferences
You may clear cookies or browser storage at any time through your browser settings. Disabling essential storage or cookies may require signing in again and re-entering your contact details when booking a property.

5. Policy Updates & Contact
We may update this Cookie Policy as features evolve. For questions, email info@nelorealestates.com or call +1 (555) 123-4567."""

DEFAULT_OUT_OF_SCOPE_MESSAGE = (
    "I am Nelo AI Property Assistant, and I can only answer questions related to the Nelo Real Estates project — "
    "such as our available properties, prices, cities, neighborhoods, agents, services, client testimonials, "
    "contact details, policies, or helping you search and book a property. Please ask a question about our real estate project!"
)


class Property(models.Model):
    STATUS_CHOICES = [
        ('FOR_SALE', 'For Sale'),
        ('FOR_RENT', 'For Rent'),
        ('SOLD', 'Sold'),
    ]

    TYPE_CHOICES = [
        ('APARTMENT', 'Apartment'),
        ('VILLA', 'Villa'),
        ('HOUSE', 'House'),
        ('COMMERCIAL', 'Commercial'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='FOR_SALE')
    property_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    city = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    bedrooms = models.IntegerField()
    bathrooms = models.IntegerField()
    area_sqft = models.IntegerField()
    cover_image = models.ImageField(upload_to='properties/covers/', blank=True, null=True)
    cover_image_fallback_url = models.CharField(
        max_length=500,
        blank=True,
        default='',
        help_text='Static asset path or external image URL used when no uploaded cover image is present.',
    )
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Properties'
        ordering = ['-created_at']

    @property
    def display_cover_image(self):
        return self.cover_image.url if self.cover_image else self.cover_image_fallback_url

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title) or 'property'
            slug = base_slug
            counter = 2
            while Property.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class PropertyImage(models.Model):
    property = models.ForeignKey(Property, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='properties/gallery/', blank=True, null=True)
    image_fallback_url = models.CharField(max_length=500, blank=True, default='')
    caption = models.CharField(max_length=200, blank=True)

    @builtins.property
    def display_image(self):
        return self.image.url if self.image else self.image_fallback_url

    def __str__(self):
        return f"{self.property.title} - Image {self.id}"


class Agent(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='agents/', blank=True, null=True)
    photo_fallback_url = models.CharField(max_length=500, blank=True, default='')
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    bio = models.TextField()
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'id']

    @property
    def display_photo(self):
        return self.photo.url if self.photo else self.photo_fallback_url

    def __str__(self):
        return self.name


class Testimonial(models.Model):
    client_name = models.CharField(max_length=100)
    client_role = models.CharField(max_length=100)
    quote = models.TextField()
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    photo = models.ImageField(upload_to='testimonials/', blank=True, null=True)
    photo_fallback_url = models.CharField(max_length=500, blank=True, default='')
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'id']

    @property
    def display_photo(self):
        return self.photo.url if self.photo else self.photo_fallback_url

    def __str__(self):
        return f"{self.client_name} - {self.rating} stars"


class CustomerProfile(models.Model):
    """Registered users and verified contacts who receive compulsory email & mobile updates."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='customer_profile',
    )
    full_name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    mobile_number = models.CharField(max_length=25)
    auth_token = models.CharField(max_length=80, blank=True, db_index=True)
    is_registered_account = models.BooleanField(default=False)
    email_updates_enabled = models.BooleanField(default=True)
    sms_updates_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Registered user'
        verbose_name_plural = 'Registered users'

    def __str__(self):
        return f"{self.full_name} ({self.email} / {self.mobile_number})"


class Inquiry(models.Model):
    INQUIRY_TYPE_CHOICES = [
        ('BUY', 'Buy'),
        ('SELL', 'Sell'),
        ('RENT', 'Rent'),
        ('SCHEDULE_TOUR', 'Schedule Tour'),
        ('BOOK_PROPERTY', 'Book Property'),
    ]

    STAGE_CHOICES = [
        ('NEW', 'New inquiry'),
        ('BUYING', 'Buying a property'),
        ('SELLING', 'Selling a property'),
        ('RENTING', 'Renting a property'),
        ('TOUR_SCHEDULED', 'Tour scheduled'),
        ('BOOKED', 'Property booked'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    SOURCE_CHOICES = [
        ('CONTACT_FORM', 'Contact Form'),
        ('AI_CHATBOT', 'AI Chatbot'),
        ('ADMIN', 'Admin'),
    ]

    customer = models.ForeignKey(
        CustomerProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='inquiries',
    )
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=25)
    inquiry_type = models.CharField(max_length=20, choices=INQUIRY_TYPE_CHOICES)
    property = models.ForeignKey(Property, on_delete=models.SET_NULL, null=True, blank=True)
    message = models.TextField()
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='CONTACT_FORM')
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='NEW')
    stage_note = models.TextField(
        blank=True,
        help_text="Optional message included in the customer's stage-update email and SMS.",
    )
    last_stage_email_sent_at = models.DateTimeField(blank=True, null=True)
    last_sms_sent_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Inquiries'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} - {self.inquiry_type}"


class InquiryTypeOption(models.Model):
    """Admin-editable labels, visibility, and option-specific email/SMS templates."""

    code = models.CharField(max_length=20, choices=Inquiry.INQUIRY_TYPE_CHOICES, unique=True)
    label = models.CharField(max_length=80)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    initial_email_subject = models.CharField(
        max_length=200,
        blank=True,
        default='',
        help_text='Supports {customer_name}, {company_name}, {property_title}, {inquiry_type_label}, {stage_label}.',
    )
    initial_email_body = models.TextField(
        blank=True,
        default='',
        help_text='Supports {customer_name}, {company_name}, {property_title}, {inquiry_type_label}, {stage_label}, {customer_phone}, {customer_email}, {note}.',
    )
    initial_sms_body = models.TextField(
        blank=True,
        default='',
        help_text='Mobile SMS text sent when a user submits this option.',
    )

    class Meta:
        ordering = ['sort_order', 'id']
        verbose_name = 'inquiry type option'
        verbose_name_plural = 'inquiry type options'

    def __str__(self):
        return self.label


class InquiryEmailTemplate(models.Model):
    """The outgoing customer email and mobile SMS for each inquiry workflow stage."""

    stage = models.CharField(max_length=20, choices=Inquiry.STAGE_CHOICES, unique=True)
    subject = models.CharField(max_length=200)
    body = models.TextField(
        help_text=(
            'Available placeholders: {customer_name}, {company_name}, {property_title}, '
            '{inquiry_type_label}, {stage_label}, {customer_phone}, {customer_email}, {note}.'
        )
    )
    sms_body = models.TextField(
        blank=True,
        default='',
        help_text='Mobile SMS notification body sent alongside the stage email.',
    )

    class Meta:
        ordering = ['stage']
        verbose_name = 'inquiry notification template'
        verbose_name_plural = 'inquiry notification templates'

    def __str__(self):
        return self.get_stage_display()


class NotificationLog(models.Model):
    """Audit log of every compulsory Email and Mobile SMS update dispatched by the platform."""

    CHANNEL_CHOICES = [
        ('EMAIL', 'Email'),
        ('SMS', 'Mobile SMS'),
    ]

    STATUS_CHOICES = [
        ('SENT', 'Sent'),
        ('SIMULATED', 'Logged (Local Console)'),
        ('FAILED', 'Failed'),
    ]

    customer = models.ForeignKey(
        CustomerProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
    )
    inquiry = models.ForeignKey(
        Inquiry,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
    )
    channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES)
    recipient = models.CharField(max_length=255)
    subject = models.CharField(max_length=255, blank=True)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    provider = models.CharField(max_length=50, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'notification log'
        verbose_name_plural = 'notification logs'

    def __str__(self):
        return f"[{self.channel}] {self.recipient} ({self.status})"


class FooterService(models.Model):
    """Editable services shown in the footer with interactive click actions."""

    ACTION_CHOICES = [
        ('FILTER_SALE', 'Filter For Sale Properties'),
        ('FILTER_RENT', 'Filter For Rent Properties'),
        ('INQUIRY', 'Open Contact Form'),
        ('MODAL', 'Open Service Details Modal'),
    ]

    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField()
    highlights = models.JSONField(default=list, blank=True)
    action_type = models.CharField(max_length=20, choices=ACTION_CHOICES, default='MODAL')
    default_inquiry_type = models.CharField(
        max_length=20,
        choices=Inquiry.INQUIRY_TYPE_CHOICES,
        default='BUY',
    )
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['sort_order', 'id']
        verbose_name = 'footer service'
        verbose_name_plural = 'footer services'

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title) or 'service'
            slug = base_slug
            counter = 2
            while FooterService.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class SiteSettings(models.Model):
    """Single editable record for the landing-page copy, images, contact details, and links."""

    company_name = models.CharField(max_length=120, default='Nelo Real Estates')
    site_title = models.CharField(
        max_length=160,
        default='Nelo Real Estates - Luxury Real Estate Agency',
    )
    site_meta_description = models.CharField(
        max_length=300,
        default='Nelo Real Estates - Find your dream home with our premium real estate services',
    )
    logo_image = models.ImageField(upload_to='site/logo/', blank=True, null=True)
    logo_image_fallback_url = models.CharField(max_length=500, blank=True, default='')
    nav_properties_label = models.CharField(max_length=40, default='Properties')
    nav_agents_label = models.CharField(max_length=40, default='Agents')
    nav_testimonials_label = models.CharField(max_length=40, default='Testimonials')
    nav_contact_label = models.CharField(max_length=40, default='Contact')
    nav_cta_label = models.CharField(max_length=60, default='Book Consultation')

    hero_title = models.CharField(max_length=200, default='Find Your Dream Home')
    hero_subtitle = models.TextField(
        default='Discover exceptional properties in the most desirable neighborhoods. Your perfect home awaits.'
    )
    hero_image = models.ImageField(upload_to='site/hero/', blank=True, null=True)
    hero_image_fallback_url = models.CharField(
        max_length=500,
        blank=True,
        default='/static/api/images/hero.jpg',
    )
    hero_search_button_label = models.CharField(max_length=40, default='Search')

    featured_title = models.CharField(max_length=120, default='Featured Properties')
    featured_subtitle = models.CharField(
        max_length=255, default='Handpicked selection of our finest properties for you'
    )
    neighborhoods_title = models.CharField(max_length=120, default='Explore Neighborhoods')
    neighborhoods_subtitle = models.CharField(
        max_length=255, default='Discover the perfect community that matches your lifestyle'
    )
    agents_title = models.CharField(max_length=120, default='Meet Our Expert Agents')
    agents_subtitle = models.CharField(
        max_length=255, default='Our dedicated team of professionals is here to guide you every step of the way'
    )
    testimonials_title = models.CharField(max_length=120, default='What Our Clients Say')
    testimonials_subtitle = models.CharField(
        max_length=255, default="Don't just take our word for it - hear from our satisfied clients"
    )

    contact_title = models.CharField(max_length=120, default='Get In Touch')
    contact_subtitle = models.CharField(
        max_length=255, default='Ready to find your dream property? Contact us today!'
    )
    contact_info_title = models.CharField(max_length=120, default='Contact Information')
    contact_form_title = models.CharField(max_length=120, default='Send Us a Message')
    office_label = models.CharField(max_length=80, default='Our Office')
    office_address_line_1 = models.CharField(max_length=160, default='123 Real Estate Avenue, Suite 100')
    office_address_line_2 = models.CharField(max_length=160, default='New York, NY 10001')
    phone_label = models.CharField(max_length=80, default='Phone')
    contact_phone = models.CharField(max_length=40, default='+1 (555) 123-4567')
    office_hours = models.CharField(max_length=120, default='Mon-Fri 9am-6pm')
    email_label = models.CharField(max_length=80, default='Email')
    contact_email = models.EmailField(default='info@nelorealestates.com')
    email_response_text = models.CharField(max_length=160, default='We reply within 24 hours')
    why_choose_us_title = models.CharField(max_length=120, default='Why Choose Us?')
    why_choose_us_points = models.JSONField(
        default=list,
        help_text='A JSON list, for example: ["Expert market knowledge", "Personalized service"].',
    )

    footer_description = models.TextField(
        default='Your trusted partner in finding the perfect property. Making real estate dreams come true since 2008.'
    )
    footer_services = models.JSONField(
        default=list,
        help_text='A JSON list of fallback service titles shown in the footer.',
    )
    facebook_url = models.URLField(blank=True, default='https://www.facebook.com/')
    instagram_url = models.URLField(blank=True, default='https://www.instagram.com/')
    linkedin_url = models.URLField(blank=True, default='https://www.linkedin.com/')
    youtube_url = models.URLField(blank=True, default='https://www.youtube.com/')
    whatsapp_number = models.CharField(
        max_length=25,
        blank=True,
        default='15551234567',
        help_text='Include country code, digits only. Example: 919876543210.',
    )

    assistant_title = models.CharField(max_length=100, default='Nelo AI Property Assistant')
    assistant_welcome_text = models.TextField(
        default='Ask me about our properties, prices, cities, neighborhoods, agents, services, or search and book a property directly here.'
    )
    assistant_out_of_scope_message = models.TextField(
        default=DEFAULT_OUT_OF_SCOPE_MESSAGE,
    )
    privacy_policy = models.TextField(default=DEFAULT_PRIVACY_POLICY, blank=True)
    terms_of_service = models.TextField(default=DEFAULT_TERMS_OF_SERVICE, blank=True)
    cookie_policy = models.TextField(default=DEFAULT_COOKIE_POLICY, blank=True)

    class Meta:
        verbose_name = 'Site settings'
        verbose_name_plural = 'Site settings'

    def __str__(self):
        return self.company_name

    @classmethod
    def get_solo(cls):
        settings_obj, _ = cls.objects.get_or_create(pk=1)
        return settings_obj


class WebsiteContent(models.Model):
    """Small, editable pieces of website copy and optional images used by the React UI."""

    key = models.SlugField(
        max_length=80,
        unique=True,
        help_text='Stable internal key used by the frontend. Do not change it after creation.',
    )
    label = models.CharField(max_length=120, help_text='Friendly name shown in the admin.')
    text = models.TextField(blank=True)
    image = models.ImageField(upload_to='site/content/', blank=True, null=True)
    image_fallback_url = models.CharField(max_length=500, blank=True, default='')
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'key']
        verbose_name = 'website content item'
        verbose_name_plural = 'website content'

    def __str__(self):
        return self.label


class SiteStat(models.Model):
    ICON_CHOICES = [
        ('BUILDING', 'Building'),
        ('USERS', 'Users'),
        ('AWARD', 'Award'),
        ('TRENDING', 'Trending up'),
    ]

    value = models.CharField(max_length=40)
    label = models.CharField(max_length=100)
    icon = models.CharField(max_length=20, choices=ICON_CHOICES, default='BUILDING')
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'id']
        verbose_name = 'site statistic'
        verbose_name_plural = 'site statistics'

    def __str__(self):
        return f"{self.value} {self.label}"


class Neighborhood(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to='site/neighborhoods/', blank=True, null=True)
    image_fallback_url = models.CharField(max_length=500, blank=True, default='')
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.name
