from django.db import models
from django.utils.text import slugify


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
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Properties'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class PropertyImage(models.Model):
    property = models.ForeignKey(Property, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='properties/gallery/')
    caption = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.property.title} - Image {self.id}"


class Agent(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='agents/', blank=True, null=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    bio = models.TextField()

    def __str__(self):
        return self.name


class Testimonial(models.Model):
    client_name = models.CharField(max_length=100)
    client_role = models.CharField(max_length=100)
    quote = models.TextField()
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    photo = models.ImageField(upload_to='testimonials/', blank=True, null=True)

    def __str__(self):
        return f"{self.client_name} - {self.rating} stars"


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

    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    inquiry_type = models.CharField(max_length=20, choices=INQUIRY_TYPE_CHOICES)
    property = models.ForeignKey(Property, on_delete=models.SET_NULL, null=True, blank=True)
    message = models.TextField()
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='NEW')
    stage_note = models.TextField(
        blank=True,
        help_text='Optional message included in the customer\'s stage-update email.',
    )
    last_stage_email_sent_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Inquiries'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} - {self.inquiry_type}"


class InquiryTypeOption(models.Model):
    """Admin-editable labels and visibility for the inquiry choices shown on the website."""

    code = models.CharField(max_length=20, choices=Inquiry.INQUIRY_TYPE_CHOICES, unique=True)
    label = models.CharField(max_length=80)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['sort_order', 'id']
        verbose_name = 'inquiry type option'
        verbose_name_plural = 'inquiry type options'

    def __str__(self):
        return self.label


class InquiryEmailTemplate(models.Model):
    """The outgoing customer email for each inquiry workflow stage."""

    stage = models.CharField(max_length=20, choices=Inquiry.STAGE_CHOICES, unique=True)
    subject = models.CharField(max_length=200)
    body = models.TextField(
        help_text=(
            'Available placeholders: {customer_name}, {company_name}, {property_title}, '
            '{inquiry_type_label}, {stage_label}, {note}.'
        )
    )

    class Meta:
        ordering = ['stage']
        verbose_name = 'inquiry email template'
        verbose_name_plural = 'inquiry email templates'

    def __str__(self):
        return self.get_stage_display()


class SiteSettings(models.Model):
    """Single editable record for the landing-page copy, contact details, and links."""

    company_name = models.CharField(max_length=120, default='Nelo Real Estates')
    logo_image = models.ImageField(upload_to='site/logo/', blank=True, null=True)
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
    hero_image_fallback_url = models.URLField(
        blank=True,
        default='https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=2075&q=80',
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
        help_text='A JSON list of the services shown in the footer.',
    )
    facebook_url = models.URLField(blank=True, default='https://www.facebook.com/')
    instagram_url = models.URLField(blank=True, default='https://www.instagram.com/')
    linkedin_url = models.URLField(blank=True, default='https://www.linkedin.com/')
    youtube_url = models.URLField(blank=True, default='https://www.youtube.com/')
    whatsapp_number = models.CharField(
        max_length=25,
        blank=True,
        default='',
        help_text='Include country code, digits only. Example: 919876543210.',
    )

    assistant_title = models.CharField(max_length=100, default='Nelo AI Property Assistant')
    assistant_welcome_text = models.TextField(
        default='Tell me a city, property type, or budget and I will help you find a property or make a booking request.'
    )
    privacy_policy = models.TextField(default='Contact us for our privacy policy.', blank=True)
    terms_of_service = models.TextField(default='Contact us for our terms of service.', blank=True)
    cookie_policy = models.TextField(default='This site uses only essential cookies.', blank=True)

    class Meta:
        verbose_name = 'Site settings'
        verbose_name_plural = 'Site settings'

    def __str__(self):
        return self.company_name

    @classmethod
    def get_solo(cls):
        settings, _ = cls.objects.get_or_create(pk=1)
        return settings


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
    image_fallback_url = models.URLField(blank=True)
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
    image_fallback_url = models.URLField(blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.name
