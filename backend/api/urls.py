from django.urls import path
from .views import (
    PropertyListView, PropertyDetailView,
    AgentListView, TestimonialListView, InquiryCreateView, SiteSettingsView
)

urlpatterns = [
    path('properties/', PropertyListView.as_view(), name='property-list'),
    path('properties/<slug:slug>/', PropertyDetailView.as_view(), name='property-detail'),
    path('agents/', AgentListView.as_view(), name='agent-list'),
    path('testimonials/', TestimonialListView.as_view(), name='testimonial-list'),
    path('site/', SiteSettingsView.as_view(), name='site-settings'),
    path('inquiries/', InquiryCreateView.as_view(), name='inquiry-create'),
]
