from django.urls import path

from .views import (
    AccountMeView,
    AgentListView,
    AssistantChatView,
    InquiryCreateView,
    LoginView,
    LogoutView,
    PropertyDetailView,
    PropertyListView,
    RegisterView,
    SiteSettingsView,
    TestimonialListView,
)

urlpatterns = [
    path('properties/', PropertyListView.as_view(), name='property-list'),
    path('properties/<slug:slug>/', PropertyDetailView.as_view(), name='property-detail'),
    path('agents/', AgentListView.as_view(), name='agent-list'),
    path('testimonials/', TestimonialListView.as_view(), name='testimonial-list'),
    path('site/', SiteSettingsView.as_view(), name='site-settings'),
    path('inquiries/', InquiryCreateView.as_view(), name='inquiry-create'),
    path('assistant/chat/', AssistantChatView.as_view(), name='assistant-chat'),
    path('auth/register/', RegisterView.as_view(), name='auth-register'),
    path('auth/login/', LoginView.as_view(), name='auth-login'),
    path('auth/logout/', LogoutView.as_view(), name='auth-logout'),
    path('auth/me/', AccountMeView.as_view(), name='auth-me'),
]
