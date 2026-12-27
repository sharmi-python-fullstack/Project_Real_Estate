from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers

from .models import (
    Agent,
    CustomerProfile,
    FooterService,
    Inquiry,
    InquiryTypeOption,
    Neighborhood,
    NotificationLog,
    Property,
    PropertyImage,
    SiteSettings,
    SiteStat,
    Testimonial,
    WebsiteContent,
)
from .services import validate_mobile_number

User = get_user_model()


class PropertyImageSerializer(serializers.ModelSerializer):
    display_image = serializers.SerializerMethodField()

    class Meta:
        model = PropertyImage
        fields = ['id', 'image', 'image_fallback_url', 'display_image', 'caption']

    def get_display_image(self, obj):
        return obj.display_image


class PropertyListSerializer(serializers.ModelSerializer):
    cover_image_url = serializers.SerializerMethodField()
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    property_type_label = serializers.CharField(source='get_property_type_display', read_only=True)

    class Meta:
        model = Property
        fields = [
            'id', 'title', 'slug', 'description', 'price', 'status', 'status_label',
            'property_type', 'property_type_label', 'city', 'address', 'bedrooms',
            'bathrooms', 'area_sqft', 'cover_image', 'cover_image_fallback_url',
            'cover_image_url', 'is_featured', 'created_at',
        ]

    def get_cover_image_url(self, obj):
        return obj.display_cover_image


class PropertyDetailSerializer(serializers.ModelSerializer):
    images = PropertyImageSerializer(many=True, read_only=True)
    cover_image_url = serializers.SerializerMethodField()
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    property_type_label = serializers.CharField(source='get_property_type_display', read_only=True)

    class Meta:
        model = Property
        fields = [
            'id', 'title', 'slug', 'description', 'price', 'status', 'status_label',
            'property_type', 'property_type_label', 'city', 'address', 'bedrooms',
            'bathrooms', 'area_sqft', 'cover_image', 'cover_image_fallback_url',
            'cover_image_url', 'is_featured', 'created_at', 'images',
        ]

    def get_cover_image_url(self, obj):
        return obj.display_cover_image


class AgentSerializer(serializers.ModelSerializer):
    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = Agent
        fields = ['id', 'name', 'role', 'photo', 'photo_fallback_url', 'photo_url', 'phone', 'email', 'bio', 'sort_order']

    def get_photo_url(self, obj):
        return obj.display_photo


class TestimonialSerializer(serializers.ModelSerializer):
    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = Testimonial
        fields = ['id', 'client_name', 'client_role', 'quote', 'rating', 'photo', 'photo_fallback_url', 'photo_url', 'sort_order']

    def get_photo_url(self, obj):
        return obj.display_photo


class CustomerProfileSerializer(serializers.ModelSerializer):
    is_staff = serializers.SerializerMethodField()

    class Meta:
        model = CustomerProfile
        fields = [
            'id', 'full_name', 'email', 'mobile_number',
            'is_registered_account', 'is_staff',
            'email_updates_enabled', 'sms_updates_enabled',
            'created_at',
        ]
        read_only_fields = ['id', 'email', 'is_registered_account', 'is_staff', 'created_at']

    def get_is_staff(self, obj):
        return bool(obj.user_id and (obj.user.is_staff or obj.user.is_superuser))


class RegisterSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=120)
    email = serializers.EmailField()
    mobile_number = serializers.CharField(max_length=25)
    password = serializers.CharField(min_length=6, write_only=True)

    def validate_email(self, value):
        normalized = value.strip().lower()
        existing_profile = CustomerProfile.objects.filter(email=normalized, is_registered_account=True).first()
        existing_user = User.objects.filter(email__iexact=normalized).first()
        if existing_profile or existing_user:
            raise serializers.ValidationError('An account with this email is already registered. Please sign in.')
        return normalized

    def validate_mobile_number(self, value):
        validated = validate_mobile_number(value)
        if not validated:
            raise serializers.ValidationError('Enter a valid mobile number (7 to 15 digits, including country code if applicable).')
        return validated


class LoginSerializer(serializers.Serializer):
    email = serializers.CharField(help_text='Registered email address or staff username.')
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        identifier = attrs.get('email', '').strip()
        password = attrs.get('password', '')
        user = (
            User.objects.filter(email__iexact=identifier).first()
            or User.objects.filter(username__iexact=identifier).first()
        )
        if not user:
            raise serializers.ValidationError({'email': 'No registered account found for this email or username.'})
        authed = authenticate(username=user.username, password=password)
        if not authed:
            raise serializers.ValidationError({'password': 'Invalid credentials.'})
        attrs['user'] = authed
        return attrs


class NotificationLogSerializer(serializers.ModelSerializer):
    channel_label = serializers.CharField(source='get_channel_display', read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = NotificationLog
        fields = [
            'id', 'channel', 'channel_label', 'recipient', 'subject',
            'message', 'status', 'status_label', 'provider', 'created_at',
        ]


class InquirySerializer(serializers.ModelSerializer):
    stage_label = serializers.CharField(source='get_stage_display', read_only=True)
    inquiry_type_label = serializers.CharField(source='get_inquiry_type_display', read_only=True)
    property_title = serializers.CharField(source='property.title', read_only=True, default='')

    class Meta:
        model = Inquiry
        fields = [
            'id', 'full_name', 'email', 'phone', 'inquiry_type', 'inquiry_type_label',
            'property', 'property_title', 'message', 'source', 'stage', 'stage_label',
            'stage_note', 'last_stage_email_sent_at', 'last_sms_sent_at', 'created_at',
        ]
        read_only_fields = ['stage', 'stage_label', 'stage_note', 'last_stage_email_sent_at', 'last_sms_sent_at', 'created_at']

    def validate_email(self, value):
        cleaned = (value or '').strip().lower()
        if not cleaned:
            raise serializers.ValidationError('Email address is compulsory to receive updates.')
        return cleaned

    def validate_phone(self, value):
        validated = validate_mobile_number(value)
        if not validated:
            raise serializers.ValidationError('A valid mobile number (7 to 15 digits) is compulsory to receive SMS updates.')
        return validated

    def validate(self, attrs):
        if attrs.get('inquiry_type') == 'BOOK_PROPERTY' and not attrs.get('property'):
            raise serializers.ValidationError({'property': 'Choose a property before submitting a booking request.'})
        return attrs


class InquiryStageUpdateSerializer(serializers.Serializer):
    stage = serializers.ChoiceField(choices=Inquiry.STAGE_CHOICES)
    stage_note = serializers.CharField(required=False, allow_blank=True, default='')


class SiteStatSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteStat
        fields = ['id', 'value', 'label', 'icon', 'sort_order']


class InquiryTypeOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InquiryTypeOption
        fields = ['code', 'label', 'sort_order']


class FooterServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = FooterService
        fields = ['id', 'title', 'slug', 'description', 'highlights', 'action_type', 'default_inquiry_type', 'sort_order']


class WebsiteContentSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = WebsiteContent
        fields = ['key', 'label', 'text', 'image', 'image_fallback_url', 'image_url', 'sort_order']

    def get_image_url(self, obj):
        return obj.image.url if obj.image else obj.image_fallback_url


class NeighborhoodSerializer(serializers.ModelSerializer):
    display_image = serializers.SerializerMethodField()

    class Meta:
        model = Neighborhood
        fields = ['id', 'name', 'description', 'image', 'image_fallback_url', 'display_image', 'sort_order']

    def get_display_image(self, obj):
        return obj.image.url if obj.image else obj.image_fallback_url


class SiteSettingsSerializer(serializers.ModelSerializer):
    logo_image_url = serializers.SerializerMethodField()
    hero_image_url = serializers.SerializerMethodField()
    stats = serializers.SerializerMethodField()
    neighborhoods = serializers.SerializerMethodField()
    inquiry_types = serializers.SerializerMethodField()
    services = serializers.SerializerMethodField()
    content = serializers.SerializerMethodField()

    class Meta:
        model = SiteSettings
        fields = [
            'company_name', 'site_title', 'site_meta_description',
            'logo_image', 'logo_image_fallback_url', 'logo_image_url',
            'nav_properties_label', 'nav_agents_label', 'nav_testimonials_label', 'nav_contact_label', 'nav_cta_label',
            'hero_title', 'hero_subtitle', 'hero_image', 'hero_image_fallback_url', 'hero_image_url', 'hero_search_button_label',
            'featured_title', 'featured_subtitle',
            'neighborhoods_title', 'neighborhoods_subtitle',
            'agents_title', 'agents_subtitle',
            'testimonials_title', 'testimonials_subtitle',
            'contact_title', 'contact_subtitle', 'contact_info_title', 'contact_form_title',
            'office_label', 'office_address_line_1', 'office_address_line_2',
            'phone_label', 'contact_phone', 'office_hours',
            'email_label', 'contact_email', 'email_response_text',
            'why_choose_us_title', 'why_choose_us_points',
            'footer_description', 'footer_services', 'services',
            'facebook_url', 'instagram_url', 'linkedin_url', 'youtube_url', 'whatsapp_number',
            'assistant_title', 'assistant_welcome_text', 'assistant_out_of_scope_message',
            'privacy_policy', 'terms_of_service', 'cookie_policy',
            'stats', 'neighborhoods', 'inquiry_types', 'content',
        ]

    def get_logo_image_url(self, obj):
        return obj.logo_image.url if obj.logo_image else obj.logo_image_fallback_url

    def get_hero_image_url(self, obj):
        return obj.hero_image.url if obj.hero_image else obj.hero_image_fallback_url

    def get_stats(self, obj):
        return SiteStatSerializer(SiteStat.objects.all(), many=True).data

    def get_neighborhoods(self, obj):
        return NeighborhoodSerializer(Neighborhood.objects.all(), many=True).data

    def get_inquiry_types(self, obj):
        return InquiryTypeOptionSerializer(
            InquiryTypeOption.objects.filter(is_active=True), many=True
        ).data

    def get_services(self, obj):
        return FooterServiceSerializer(
            FooterService.objects.filter(is_active=True), many=True
        ).data

    def get_content(self, obj):
        items = WebsiteContentSerializer(WebsiteContent.objects.all(), many=True).data
        return {item['key']: item for item in items}
