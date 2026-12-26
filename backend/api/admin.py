from django.contrib import admin, messages
from django.db import transaction

from .models import (
    Agent,
    InquiryEmailTemplate,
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
from .services import send_inquiry_stage_email, send_property_sold_notifications


admin.site.site_header = 'Nelo Real Estates Administration'
admin.site.site_title = 'Nelo Real Estates Admin'
admin.site.index_title = 'Website content and property management'


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 3
    fields = ['image', 'caption']


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'status', 'property_type', 'city', 'bedrooms', 'bathrooms', 'is_featured', 'created_at']
    list_filter = ['status', 'property_type', 'city', 'is_featured']
    search_fields = ['title', 'city', 'address', 'description']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_featured', 'status']
    inlines = [PropertyImageInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'description', 'price', 'cover_image')
        }),
        ('Property Details', {
            'fields': ('status', 'property_type', 'bedrooms', 'bathrooms', 'area_sqft')
        }),
        ('Location', {
            'fields': ('city', 'address')
        }),
        ('Options', {
            'fields': ('is_featured',)
        }),
    )

    def save_model(self, request, obj, form, change):
        previous_status = None
        if change and obj.pk:
            previous_status = Property.objects.filter(pk=obj.pk).values_list('status', flat=True).first()

        super().save_model(request, obj, form, change)

        if previous_status != 'SOLD' and obj.status == 'SOLD':
            property_id = obj.pk
            transaction.on_commit(
                lambda: send_property_sold_notifications(Property.objects.get(pk=property_id))
            )
            self.message_user(
                request,
                'The property was marked as sold. Customers with enquiries for this property will receive a notification.',
                level=messages.INFO,
            )


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ['name', 'role', 'email', 'phone']
    search_fields = ['name', 'email', 'role']


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['client_name', 'client_role', 'rating']
    list_filter = ['rating']
    search_fields = ['client_name', 'quote']


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'inquiry_type', 'stage', 'property', 'created_at']
    list_filter = ['inquiry_type', 'stage', 'created_at']
    search_fields = ['full_name', 'email', 'message']
    readonly_fields = ['created_at', 'last_stage_email_sent_at']
    date_hierarchy = 'created_at'
    list_editable = ['stage']
    fieldsets = (
        ('Customer', {
            'fields': ('full_name', 'email', 'phone')
        }),
        ('Request', {
            'fields': ('inquiry_type', 'property', 'message')
        }),
        ('Workflow and customer email', {
            'fields': ('stage', 'stage_note', 'last_stage_email_sent_at'),
            'description': 'Changing the stage sends this customer the matching Inquiry email template after the record is saved.',
        }),
        ('Record details', {
            'fields': ('created_at',)
        }),
    )

    def save_model(self, request, obj, form, change):
        previous_stage = None
        if change and obj.pk:
            previous_stage = Inquiry.objects.filter(pk=obj.pk).values_list('stage', flat=True).first()

        super().save_model(request, obj, form, change)

        if not change or previous_stage != obj.stage:
            inquiry_id = obj.pk
            transaction.on_commit(
                lambda: send_inquiry_stage_email(Inquiry.objects.get(pk=inquiry_id))
            )
            self.message_user(
                request,
                f'A {obj.get_stage_display().lower()} email will be sent to {obj.email}.',
                level=messages.INFO,
            )


@admin.register(InquiryTypeOption)
class InquiryTypeOptionAdmin(admin.ModelAdmin):
    list_display = ['label', 'code', 'is_active', 'sort_order']
    list_editable = ['is_active', 'sort_order']
    list_filter = ['is_active']
    ordering = ['sort_order', 'id']


@admin.register(InquiryEmailTemplate)
class InquiryEmailTemplateAdmin(admin.ModelAdmin):
    list_display = ['stage', 'subject']
    search_fields = ['subject', 'body']
    fieldsets = (
        ('Workflow stage', {'fields': ('stage',)}),
        ('Email content', {
            'fields': ('subject', 'body'),
            'description': 'Use the placeholders listed below the body field to personalize each email.',
        }),
    )


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Brand and navigation', {
            'fields': ('company_name', 'logo_image', 'nav_properties_label', 'nav_agents_label', 'nav_testimonials_label', 'nav_contact_label', 'nav_cta_label')
        }),
        ('Hero', {
            'fields': ('hero_title', 'hero_subtitle', 'hero_image', 'hero_image_fallback_url', 'hero_search_button_label')
        }),
        ('Section headings', {
            'fields': ('featured_title', 'featured_subtitle', 'neighborhoods_title', 'neighborhoods_subtitle', 'agents_title', 'agents_subtitle', 'testimonials_title', 'testimonials_subtitle')
        }),
        ('Contact section', {
            'fields': ('contact_title', 'contact_subtitle', 'contact_info_title', 'contact_form_title', 'office_label', 'office_address_line_1', 'office_address_line_2', 'phone_label', 'contact_phone', 'office_hours', 'email_label', 'contact_email', 'email_response_text', 'why_choose_us_title', 'why_choose_us_points')
        }),
        ('Footer, contact shortcuts, and social links', {
            'fields': ('footer_description', 'footer_services', 'whatsapp_number', 'facebook_url', 'instagram_url', 'linkedin_url', 'youtube_url')
        }),
        ('Property assistant', {
            'fields': ('assistant_title', 'assistant_welcome_text')
        }),
        ('Legal content', {
            'fields': ('privacy_policy', 'terms_of_service', 'cookie_policy')
        }),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SiteStat)
class SiteStatAdmin(admin.ModelAdmin):
    list_display = ['value', 'label', 'icon', 'sort_order']
    list_editable = ['sort_order']
    ordering = ['sort_order']


@admin.register(Neighborhood)
class NeighborhoodAdmin(admin.ModelAdmin):
    list_display = ['name', 'sort_order']
    list_editable = ['sort_order']
    ordering = ['sort_order']


@admin.register(WebsiteContent)
class WebsiteContentAdmin(admin.ModelAdmin):
    list_display = ['label', 'key', 'has_image', 'sort_order']
    list_editable = ['sort_order']
    search_fields = ['label', 'key', 'text']
    ordering = ['sort_order', 'key']

    def get_readonly_fields(self, request, obj=None):
        return ['key'] if obj else []

    @admin.display(boolean=True, description='Image')
    def has_image(self, obj):
        return bool(obj.image or obj.image_fallback_url)
