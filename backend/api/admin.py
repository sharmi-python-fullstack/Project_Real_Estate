from django.contrib import admin, messages
from django.db import transaction

from .models import (
    Agent,
    CustomerProfile,
    FooterService,
    Inquiry,
    InquiryEmailTemplate,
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
from .services import (
    send_inquiry_notifications,
    send_property_sold_notifications,
    send_registered_users_property_alert,
)


admin.site.site_header = 'Nelo Real Estates Administration'
admin.site.site_title = 'Nelo Real Estates Admin'
admin.site.index_title = 'Website content and property management'


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 2
    fields = ['image', 'image_fallback_url', 'caption']


@admin.action(description='Send Email & Mobile SMS property update to all registered users')
def notify_registered_users_about_property(modeladmin, request, queryset):
    total_email = 0
    total_sms = 0
    for prop in queryset:
        result = send_registered_users_property_alert(prop)
        total_email += result['email_count']
        total_sms += result['sms_count']
    modeladmin.message_user(
        request,
        f'Dispatched {total_email} email(s) and {total_sms} mobile SMS update(s) to registered users.',
        level=messages.SUCCESS,
    )


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'status', 'property_type', 'city', 'bedrooms', 'bathrooms', 'is_featured', 'created_at']
    list_filter = ['status', 'property_type', 'city', 'is_featured']
    search_fields = ['title', 'city', 'address', 'description']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_featured', 'status']
    inlines = [PropertyImageInline]
    actions = [notify_registered_users_about_property]
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'description', 'price', 'cover_image', 'cover_image_fallback_url')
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
                'The property was marked as sold. Customers with enquiries for this property will receive compulsory email and mobile SMS notifications.',
                level=messages.INFO,
            )


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ['name', 'role', 'email', 'phone', 'sort_order']
    list_editable = ['sort_order']
    search_fields = ['name', 'email', 'role']
    ordering = ['sort_order', 'id']


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['client_name', 'client_role', 'rating', 'sort_order']
    list_editable = ['sort_order']
    list_filter = ['rating']
    search_fields = ['client_name', 'quote']
    ordering = ['sort_order', 'id']


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'mobile_number', 'is_registered_account', 'email_updates_enabled', 'sms_updates_enabled', 'created_at']
    list_filter = ['is_registered_account', 'email_updates_enabled', 'sms_updates_enabled']
    search_fields = ['full_name', 'email', 'mobile_number']
    readonly_fields = ['created_at', 'updated_at', 'auth_token']


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'phone', 'inquiry_type', 'source', 'stage', 'property', 'created_at']
    list_filter = ['inquiry_type', 'stage', 'source', 'created_at']
    search_fields = ['full_name', 'email', 'phone', 'message']
    readonly_fields = ['created_at', 'last_stage_email_sent_at', 'last_sms_sent_at']
    date_hierarchy = 'created_at'
    list_editable = ['stage']
    fieldsets = (
        ('Customer', {
            'fields': ('customer', 'full_name', 'email', 'phone')
        }),
        ('Request', {
            'fields': ('inquiry_type', 'property', 'message', 'source')
        }),
        ('Workflow, email, and mobile SMS updates', {
            'fields': ('stage', 'stage_note', 'last_stage_email_sent_at', 'last_sms_sent_at'),
            'description': 'Changing the stage compulsorily sends both the matching Email and Mobile SMS update to this customer after saving.',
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
                lambda: send_inquiry_notifications(Inquiry.objects.get(pk=inquiry_id), is_new=not change)
            )
            self.message_user(
                request,
                f'A {obj.get_stage_display().lower()} update will be sent via Email ({obj.email}) and Mobile SMS ({obj.phone}).',
                level=messages.INFO,
            )


@admin.register(InquiryTypeOption)
class InquiryTypeOptionAdmin(admin.ModelAdmin):
    list_display = ['label', 'code', 'is_active', 'sort_order']
    list_editable = ['is_active', 'sort_order']
    list_filter = ['is_active']
    ordering = ['sort_order', 'id']
    fieldsets = (
        ('Option Settings', {'fields': ('code', 'label', 'is_active', 'sort_order')}),
        ('Compulsory Email & Mobile SMS Templates for this Option', {
            'fields': ('initial_email_subject', 'initial_email_body', 'initial_sms_body'),
        }),
    )


@admin.register(InquiryEmailTemplate)
class InquiryEmailTemplateAdmin(admin.ModelAdmin):
    list_display = ['stage', 'subject']
    search_fields = ['subject', 'body', 'sms_body']
    fieldsets = (
        ('Workflow stage', {'fields': ('stage',)}),
        ('Email & Mobile SMS content', {
            'fields': ('subject', 'body', 'sms_body'),
            'description': 'Use the placeholders listed below the body field to personalize both email and SMS updates.',
        }),
    )


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ['channel', 'recipient', 'status', 'provider', 'subject', 'created_at']
    list_filter = ['channel', 'status', 'provider', 'created_at']
    search_fields = ['recipient', 'subject', 'message']
    readonly_fields = ['customer', 'inquiry', 'channel', 'recipient', 'subject', 'message', 'status', 'provider', 'error_message', 'created_at']


@admin.register(FooterService)
class FooterServiceAdmin(admin.ModelAdmin):
    list_display = ['title', 'action_type', 'default_inquiry_type', 'is_active', 'sort_order']
    list_editable = ['is_active', 'sort_order']
    prepopulated_fields = {'slug': ('title',)}
    ordering = ['sort_order', 'id']


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Brand and navigation', {
            'fields': (
                'company_name', 'site_title', 'site_meta_description',
                'logo_image', 'logo_image_fallback_url',
                'nav_properties_label', 'nav_agents_label', 'nav_testimonials_label',
                'nav_contact_label', 'nav_cta_label',
            )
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
            'fields': ('assistant_title', 'assistant_welcome_text', 'assistant_out_of_scope_message')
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
