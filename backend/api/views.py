from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .assistant import handle_assistant_message
from .models import Agent, CustomerProfile, Inquiry, Property, Testimonial
from .serializers import (
    AgentSerializer,
    CustomerProfileSerializer,
    InquirySerializer,
    LoginSerializer,
    NotificationLogSerializer,
    PropertyDetailSerializer,
    PropertyListSerializer,
    RegisterSerializer,
    SiteSettingsSerializer,
    TestimonialSerializer,
)
from .services import (
    generate_auth_token,
    get_site_settings,
    is_live_email_configured,
    is_live_sms_configured,
    send_inquiry_notifications,
    send_registration_notifications,
    upsert_customer_profile,
)

User = get_user_model()


def _get_customer_from_request(request):
    auth_header = request.headers.get('Authorization', '')
    token = ''
    if auth_header.startswith('Bearer '):
        token = auth_header[7:].strip()
    elif auth_header.startswith('Token '):
        token = auth_header[6:].strip()
    if not token:
        return None
    return CustomerProfile.objects.filter(auth_token=token).select_related('user').first()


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

        min_price = self.request.query_params.get('min_price')
        if min_price is not None:
            try:
                queryset = queryset.filter(price__gte=float(min_price))
            except ValueError:
                pass

        bedrooms = self.request.query_params.get('bedrooms')
        if bedrooms is not None:
            try:
                queryset = queryset.filter(bedrooms__gte=int(bedrooms))
            except ValueError:
                pass

        search = self.request.query_params.get('search', '').strip()
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(city__icontains=search)
                | Q(address__icontains=search)
                | Q(property_type__icontains=search)
                | Q(description__icontains=search)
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
        data = SiteSettingsSerializer(get_site_settings(), context={'request': request}).data
        data['notification_capabilities'] = {
            'email_configured': is_live_email_configured(),
            'sms_configured': is_live_sms_configured(),
        }
        return Response(data)


class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        with transaction.atomic():
            user = User.objects.create_user(
                username=data['email'],
                email=data['email'],
                password=data['password'],
                first_name=data['full_name'][:150],
            )
            profile = upsert_customer_profile(
                full_name=data['full_name'],
                email=data['email'],
                mobile_number=data['mobile_number'],
                user=user,
                is_registered_account=True,
            )
            token = generate_auth_token(profile)

        notifications = send_registration_notifications(profile)
        return Response(
            {
                'message': 'Registration successful! Compulsory updates are enabled for your email and mobile number.',
                'token': token,
                'user': CustomerProfileSerializer(profile).data,
                'notifications': notifications,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        profile = getattr(user, 'customer_profile', None)
        if profile is None:
            profile = upsert_customer_profile(
                full_name=user.first_name or user.username,
                email=user.email,
                mobile_number='+10000000000',
                user=user,
                is_registered_account=True,
            )
        token = profile.auth_token or generate_auth_token(profile)
        inquiries = InquirySerializer(profile.inquiries.all()[:20], many=True).data
        logs = NotificationLogSerializer(profile.notifications.all()[:30], many=True).data
        return Response(
            {
                'message': f'Welcome back, {profile.full_name}!',
                'token': token,
                'user': CustomerProfileSerializer(profile).data,
                'inquiries': inquiries,
                'notifications': logs,
            }
        )


class LogoutView(APIView):
    def post(self, request):
        profile = _get_customer_from_request(request)
        if profile:
            profile.auth_token = ''
            profile.save(update_fields=['auth_token', 'updated_at'])
        return Response({'message': 'Signed out successfully.'})


class AccountMeView(APIView):
    def get(self, request):
        profile = _get_customer_from_request(request)
        if not profile:
            return Response({'detail': 'Authentication required.'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({
            'user': CustomerProfileSerializer(profile).data,
            'inquiries': InquirySerializer(profile.inquiries.all()[:25], many=True).data,
            'notifications': NotificationLogSerializer(profile.notifications.all()[:40], many=True).data,
        })

    def patch(self, request):
        profile = _get_customer_from_request(request)
        if not profile:
            return Response({'detail': 'Authentication required.'}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = CustomerProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        if 'mobile_number' in request.data:
            from .services import validate_mobile_number

            if not validate_mobile_number(request.data.get('mobile_number')):
                return Response(
                    {'mobile_number': ['Enter a valid mobile number (7 to 15 digits).']},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        serializer.save()
        return Response({
            'message': 'Profile preferences updated.',
            'user': serializer.data,
        })


class InquiryCreateView(generics.CreateAPIView):
    queryset = Inquiry.objects.all()
    serializer_class = InquirySerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        authed_customer = _get_customer_from_request(request)
        customer = authed_customer or upsert_customer_profile(
            full_name=serializer.validated_data['full_name'],
            email=serializer.validated_data['email'],
            mobile_number=serializer.validated_data['phone'],
        )
        if authed_customer:
            upsert_customer_profile(
                full_name=serializer.validated_data['full_name'],
                email=authed_customer.email,
                mobile_number=serializer.validated_data['phone'],
                user=authed_customer.user,
            )

        inquiry = serializer.save(customer=customer)
        delivery = send_inquiry_notifications(inquiry, is_new=True)
        headers = self.get_success_headers(serializer.data)

        option_label = inquiry.get_inquiry_type_display()
        if inquiry.inquiry_type == 'BOOK_PROPERTY':
            message = (
                f'Your booking request for {inquiry.property.title} has been received! '
                f'Confirmation updates have been sent to {inquiry.email} and {inquiry.phone}.'
            )
        else:
            message = (
                f'Thank you! Your {option_label.lower()} inquiry has been received, and '
                f'updates have been sent to {inquiry.email} and {inquiry.phone}.'
            )

        return Response(
            {
                'message': message,
                'stage_email_sent': delivery['email_sent'],
                'email_sent': delivery['email_sent'],
                'email_status': delivery['email_status'],
                'email_error': delivery['email_error'],
                'sms_sent': delivery['sms_sent'],
                'sms_status': delivery['sms_status'],
                'sms_error': delivery['sms_error'],
                'notifications_sent': {
                    'email': inquiry.email if delivery['email_sent'] else None,
                    'mobile': inquiry.phone if delivery['sms_sent'] else None,
                    'email_status': delivery['email_status'],
                    'sms_status': delivery['sms_status'],
                },
                'data': InquirySerializer(inquiry).data,
            },
            status=status.HTTP_201_CREATED,
            headers=headers,
        )


class AssistantChatView(APIView):
    def post(self, request):
        user_message = request.data.get('message', '')
        selected_property_id = request.data.get('selected_property_id')
        if not str(user_message).strip():
            return Response(
                {'detail': 'Please enter a project-related question or property search.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result = handle_assistant_message(
            user_message,
            selected_property_id=selected_property_id,
            request=request,
        )
        return Response(result, status=status.HTTP_200_OK)
