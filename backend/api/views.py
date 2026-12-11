from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Agent, Inquiry, Property, Testimonial
from .serializers import (
    AgentSerializer,
    InquirySerializer,
    PropertyDetailSerializer,
    PropertyListSerializer,
    SiteSettingsSerializer,
    TestimonialSerializer,
)
from .services import get_site_settings, send_booking_confirmation


class PropertyListView(generics.ListAPIView):
    queryset = Property.objects.all()
    serializer_class = PropertyListSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['city', 'property_type', 'status', 'is_featured']
    ordering_fields = ['price', 'created_at']

    def get_queryset(self):
        queryset = super().get_queryset()

        max_price = self.request.query_params.get('max_price')
        if max_price is not None:
            try:
                queryset = queryset.filter(price__lte=float(max_price))
            except ValueError:
                pass

        search = self.request.query_params.get('search', '').strip()
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(city__icontains=search)
                | Q(address__icontains=search)
                | Q(property_type__icontains=search)
            )

        return queryset


class PropertyDetailView(generics.RetrieveAPIView):
    queryset = Property.objects.all()
    serializer_class = PropertyDetailSerializer
    lookup_field = 'slug'


class AgentListView(generics.ListAPIView):
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer


class TestimonialListView(generics.ListAPIView):
    queryset = Testimonial.objects.all()
    serializer_class = TestimonialSerializer


class SiteSettingsView(APIView):
    def get(self, request):
        return Response(SiteSettingsSerializer(get_site_settings()).data)


class InquiryCreateView(generics.CreateAPIView):
    queryset = Inquiry.objects.all()
    serializer_class = InquirySerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        inquiry = serializer.save()
        booking_confirmation_sent = send_booking_confirmation(inquiry)
        headers = self.get_success_headers(serializer.data)

        message = 'Thank you for your inquiry! We will get back to you soon.'
        if inquiry.inquiry_type == 'BOOK_PROPERTY':
            message = 'Your booking request has been received. We will contact you shortly.'

        return Response(
            {
                'message': message,
                'booking_confirmation_sent': booking_confirmation_sent,
                'data': InquirySerializer(inquiry).data,
            },
            status=status.HTTP_201_CREATED,
            headers=headers,
        )
