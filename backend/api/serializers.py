from rest_framework import serializers

from .models import (
    Agent,
    Inquiry,
    InquiryTypeOption,
    Neighborhood,
    Property,
    PropertyImage,
    SiteSettings,
    SiteStat,
    Testimonial,
    WebsiteContent,
)


class PropertyImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyImage
        fields = ['id', 'image', 'caption']


class PropertyListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Property
        fields = [
            'id', 'title', 'slug', 'price', 'status', 'property_type',
            'city', 'address', 'bedrooms', 'bathrooms', 'area_sqft',
            'cover_image', 'is_featured', 'created_at',
        ]


class PropertyDetailSerializer(serializers.ModelSerializer):
    images = PropertyImageSerializer(many=True, read_only=True)

    class Meta:
        model = Property
        fields = [
            'id', 'title', 'slug', 'description', 'price', 'status',
            'property_type', 'city', 'address', 'bedrooms', 'bathrooms',
            'area_sqft', 'cover_image', 'is_featured', 'created_at', 'images',
        ]


class AgentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Agent
        fields = ['id', 'name', 'role', 'photo', 'phone', 'email', 'bio']


class TestimonialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Testimonial
        fields = ['id', 'client_name', 'client_role', 'quote', 'rating', 'photo']


class InquirySerializer(serializers.ModelSerializer):
    stage_label = serializers.CharField(source='get_stage_display', read_only=True)

    class Meta:
        model = Inquiry
        fields = [
            'id', 'full_name', 'email', 'phone', 'inquiry_type',
            'property', 'message', 'stage', 'stage_label', 'created_at',
        ]
        read_only_fields = ['stage', 'stage_label', 'created_at']

    def validate(self, attrs):
        if attrs.get('inquiry_type') == 'BOOK_PROPERTY' and not attrs.get('property'):
            raise serializers.ValidationError({'property': 'Choose a property before submitting a booking request.'})
        return attrs


class SiteStatSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteStat
        fields = ['id', 'value', 'label', 'icon', 'sort_order']


class InquiryTypeOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InquiryTypeOption
        fields = ['code', 'label', 'sort_order']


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
    hero_image_url = serializers.SerializerMethodField()
    stats = serializers.SerializerMethodField()
    neighborhoods = serializers.SerializerMethodField()
    inquiry_types = serializers.SerializerMethodField()
    content = serializers.SerializerMethodField()

    class Meta:
        model = SiteSettings
        fields = [
            'company_name', 'logo_image',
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
            'footer_description', 'footer_services',
            'facebook_url', 'instagram_url', 'linkedin_url', 'youtube_url', 'whatsapp_number',
            'assistant_title', 'assistant_welcome_text',
            'privacy_policy', 'terms_of_service', 'cookie_policy',
            'stats', 'neighborhoods', 'inquiry_types', 'content',
        ]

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

    def get_content(self, obj):
        items = WebsiteContentSerializer(WebsiteContent.objects.all(), many=True).data
        return {item['key']: item for item in items}
