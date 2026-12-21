
from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.conf import settings
from .models import NationalPark
from .serializers import NationalParkSerializer
from .models import NationalPark, Activity, VisitSlot
from django.db.models import Q
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import VisitorProfile
from .serializers import VisitorProfileSerializer
from .permissions import IsVisitor, IsRanger
from django.db import transaction
from django.db.models import Sum
from .models import Booking
from .serializers import BookingSerializer
import uuid
from .models import Payment
from .serializers import PaymentSerializer
from .models import Payment, Permit, Booking, NationalPark, VisitSlot
from .serializers import PaymentSerializer, PermitSerializer
from django.db import transaction
from django.utils import timezone
from django.db.models import Count
from django.db.models.functions import TruncMonth


@api_view(['GET'])
@permission_classes([AllowAny])
def park_list(request):
    """
    Return all active national parks.
    """

    parks = NationalPark.objects.filter(
        is_active=True
    ).order_by('name')

    serializer = NationalParkSerializer(
        parks,
        many=True
    )

    return Response(serializer.data)

from .models import Activity
from .serializers import ActivitySerializer


@api_view(['GET'])
@permission_classes([AllowAny])
def activity_list(request):
    activities = Activity.objects.filter(
        is_active=True
    ).select_related('park').order_by('name')

    serializer = ActivitySerializer(activities, many=True)

    return Response(serializer.data)
from .serializers import VisitSlotSerializer


@api_view(['GET'])
@permission_classes([AllowAny])
def visit_slot_list(request):
    now = timezone.localtime()

    slots = VisitSlot.objects.filter(
        Q(visit_date__gt=now.date()) |
        Q(visit_date=now.date(), start_time__gte=now.time()),
        is_active=True
    ).select_related(
        'activity',
        'activity__park'
    ).order_by('visit_date', 'start_time')

    serializer = VisitSlotSerializer(slots, many=True)

    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_visitor_profile(request):

    # Get the authenticated visitor's Supabase identity
    user_id = request.user.id
    email = request.user.email

    if not email:
        return Response(
            {"error": "A verified email address is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Prevent duplicate visitor profiles
    if VisitorProfile.objects.filter(supabase_uid=user_id).exists():
        return Response(
            {"error": "Your visitor profile already exists."},
            status=status.HTTP_409_CONFLICT
        )

    serializer = VisitorProfileSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save(
            supabase_uid=user_id,
            email=email,
            role='VISITOR'
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['GET'])
@permission_classes([IsVisitor])
def my_visitor_profile(request):
    profile = request.user.profile
    serializer = VisitorProfileSerializer(profile)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsRanger])
def create_park(request):
    serializer = NationalParkSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )

@api_view(['PATCH'])
@permission_classes([IsRanger])
def update_park(request, park_id):
    try:
        park = NationalPark.objects.get(id=park_id)
    except NationalPark.DoesNotExist:
        return Response(
            {"error": "National park not found."},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = NationalParkSerializer(
        park,
        data=request.data,
        partial=True
    )

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )

@api_view(['DELETE'])
@permission_classes([IsRanger])
def delete_park(request, park_id):
    try:
        park = NationalPark.objects.get(id=park_id)
    except NationalPark.DoesNotExist:
        return Response(
            {"error": "National park not found."},
            status=status.HTTP_404_NOT_FOUND
        )

    park.delete()

    return Response(
        {"message": "National park deleted successfully."},
        status=status.HTTP_200_OK
    )


@api_view(['GET', 'POST'])
@permission_classes([IsVisitor])
def my_bookings(request):

    # GET: Return bookings belonging only to the logged-in visitor.
    if request.method == 'GET':
        bookings = Booking.objects.filter(
            visitor=request.user.profile
        ).select_related(
            'visit_slot',
            'visit_slot__activity',
            'visit_slot__activity__park'
        ).order_by('-created_at')

        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data)

    # POST: Validate the submitted booking information.
    serializer = BookingSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    visitor_count = serializer.validated_data['visitor_count']
    submitted_slot = serializer.validated_data['visit_slot']

    try:
        with transaction.atomic():

            # Lock the park first to protect its daily capacity.
            park = NationalPark.objects.select_for_update().get(
                pk=submitted_slot.activity.park_id
            )

            # Lock the selected visit slot.
            slot = VisitSlot.objects.select_for_update().select_related(
                'activity'
            ).get(pk=submitted_slot.pk)

            if not park.is_active or not slot.is_active or not slot.activity.is_active:
                return Response(
                    {"error": "This park, activity or visit slot is unavailable."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Reject past dates and elapsed visit times.
            now = timezone.localtime()

            if slot.visit_date < now.date():
                return Response(
                    {"error": "You cannot book a past visit date."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if (
                slot.visit_date == now.date()
                and slot.start_time
                and slot.start_time <= now.time()
            ):
                return Response(
                    {"error": "This visit time has already passed."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            active_statuses = ['PENDING', 'CONFIRMED']

            # Check the selected slot's remaining capacity.
            slot_booked = Booking.objects.filter(
                visit_slot=slot,
                status__in=active_statuses
            ).aggregate(total=Sum('visitor_count'))['total'] or 0

            if slot_booked + visitor_count > slot.capacity:
                return Response(
                    {
                        "error": "Not enough capacity in this visit slot.",
                        "remaining_capacity": max(0, slot.capacity - slot_booked)
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Also enforce the park's total daily visitor limit.
            park_booked = Booking.objects.filter(
                visit_slot__activity__park=park,
                visit_slot__visit_date=slot.visit_date,
                status__in=active_statuses
            ).aggregate(total=Sum('visitor_count'))['total'] or 0

            if park_booked + visitor_count > park.daily_limit:
                return Response(
                    {
                        "error": "The park's daily visitor limit would be exceeded.",
                        "remaining_capacity": max(0, park.daily_limit - park_booked)
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Calculate price using the database, not visitor input.
            total_amount = slot.activity.price * visitor_count

            booking = serializer.save(
                visitor=request.user.profile,
                total_amount=total_amount,
                status='PENDING'
            )

        return Response(
            BookingSerializer(booking).data,
            status=status.HTTP_201_CREATED
        )

    except NationalPark.DoesNotExist:
        return Response(
            {"error": "National park not found."},
            status=status.HTTP_404_NOT_FOUND
        )

    except VisitSlot.DoesNotExist:
        return Response(
            {"error": "Visit slot not found."},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET', 'POST'])
@permission_classes([IsVisitor])
def my_payments(request):

    # GET: Return payments belonging to the logged-in visitor
    if request.method == 'GET':
        payments = Payment.objects.filter(
            booking__visitor=request.user.profile
        ).select_related(
            'booking'
        ).order_by('-created_at')

        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)


    # POST: Create a simulated successful payment

    # Prevent simulated payments when demo mode is disabled.
    if not settings.DEMO_PAYMENTS_ENABLED:
      return Response(
        {
            "error": (
                "Simulated payments are disabled. "
                "A real payment provider must be configured."
            )
        },
        status=status.HTTP_503_SERVICE_UNAVAILABLE
    )

    # POST: Create a simulated successful payment
    booking_id = request.data.get('booking_id')
    payment_method = request.data.get('payment_method')

    # Validate booking ID
    try:
        booking_id = int(booking_id)
        if booking_id <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return Response(
            {"error": "Please provide a valid booking_id."},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Validate payment method
    allowed_methods = [
        'MOBILE_MONEY',
        'CARD',
        'BANK_TRANSFER',
        'CASH'
    ]

    if payment_method not in allowed_methods:
        return Response(
            {
                "error": "Invalid payment method.",
                "allowed_methods": allowed_methods
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():

            # Find and lock the visitor's booking
            booking = Booking.objects.select_for_update().select_related(
                'visit_slot__activity__park'
            ).get(
                pk=booking_id,
                visitor=request.user.profile
            )

            # Only pending bookings can be paid
            if booking.status != 'PENDING':
                return Response(
                    {"error": "This booking cannot be paid."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Prevent duplicate successful payments
            if Payment.objects.filter(
                booking=booking,
                status='SUCCESSFUL'
            ).exists():
                return Response(
                    {"error": "This booking has already been paid."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Generate transaction reference
            transaction_reference = (
                f"DEMO-{uuid.uuid4().hex[:12].upper()}"
            )

            # Create simulated successful payment

            payment = Payment.objects.create(
                booking=booking,
                amount=booking.total_amount,
                currency='RWF',
                payment_method=payment_method,
                transaction_reference=transaction_reference,
                status='SUCCESSFUL',
                paid_at=timezone.now()
            )

            # Confirm booking
            booking.status = 'CONFIRMED'
            booking.save(
                update_fields=['status', 'updated_at']
            )

            # Automatically generate visit permit
            permit, created = Permit.objects.get_or_create(
                booking=booking,
                defaults={
                    'park': booking.visit_slot.activity.park,
                    'visitor': booking.visitor,
                    'visit_date': booking.visit_slot.visit_date,
                    'visitors': booking.visitor_count,
                    'status': 'ACTIVE'
                }
            )

        payment_data = PaymentSerializer(payment).data
        permit_data = PermitSerializer(permit).data

        return Response(
            {
                "message": "Simulated payment completed successfully.",
                "payment": payment_data,
                "booking_status": booking.status,
                "permit_created": created,
                "permit": permit_data
            },
            status=status.HTTP_201_CREATED
        )

    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found."},
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['GET'])
@permission_classes([IsVisitor])
def my_permits(request):
    permits = Permit.objects.filter(
        visitor=request.user.profile
    ).select_related(
        'park',
        'visitor',
        'booking'
    ).order_by('-issued_at')

    serializer = PermitSerializer(permits, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsVisitor])
def permit_detail(request, permit_id):
    try:
        permit = Permit.objects.select_related(
            'park',
            'visitor',
            'booking'
        ).get(
            pk=permit_id,
            visitor=request.user.profile
        )

    except Permit.DoesNotExist:
        return Response(
            {"error": "Permit not found."},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = PermitSerializer(permit)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsRanger])
def monthly_permit_analytics(request):

    analytics = Permit.objects.annotate(
        month=TruncMonth('visit_date')
    ).values(
        'park_id',
        'park__name',
        'month'
    ).annotate(
        total_permits=Count('id'),
        total_visitors=Sum('visitors')
    ).order_by(
        'month',
        'park__name'
    )

    results = [
        {
            'park_id': item['park_id'],
            'park_name': item['park__name'],
            'month': item['month'].strftime('%Y-%m'),
            'total_permits': item['total_permits'],
            'total_visitors': item['total_visitors'],
        }
        for item in analytics
    ]

    return Response(results)


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def account_role(request):
    """
    Return the role of the authenticated Supabase account.
    """

    profile = getattr(request.user, 'profile', None)

    if profile is None:
        return Response(
            {"error": "No application profile exists for this account."},
            status=status.HTTP_403_FORBIDDEN
        )

    if profile.role not in ['VISITOR', 'RANGER']:
        return Response(
            {"error": "Invalid account role."},
            status=status.HTTP_403_FORBIDDEN
        )

    return Response({
        "role": profile.role,
        "full_name": profile.full_name,
        "email": profile.email,
        "dashboard": (
            "/dashboard/"
            if profile.role == "VISITOR"
            else "/ranger/dashboard/"
        )
    })


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
