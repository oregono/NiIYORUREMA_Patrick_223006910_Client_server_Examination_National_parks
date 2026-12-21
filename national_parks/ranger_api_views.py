
from django.db import transaction
from django.db.models import Count, Sum, Q
from django.utils import timezone
from django.shortcuts import get_object_or_404

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .permissions import IsRanger
from .models import (
    VisitorProfile,
    NationalPark,
    Activity,
    VisitSlot,
    Booking,
    Payment,
    Permit,
)
from .serializers import (
    NationalParkSerializer,
    ActivitySerializer,
    VisitSlotSerializer,
    VisitorProfileSerializer,
    RangerVisitorSerializer,
    BookingSerializer,
    PaymentSerializer,
    PermitSerializer,
)


# =========================================================
# 1. RANGER DASHBOARD OVERVIEW
# =========================================================

@api_view(['GET'])
@permission_classes([IsRanger])
def ranger_dashboard_stats(request):

    today = timezone.localdate()

    return Response({
        'total_parks': NationalPark.objects.count(),

        'active_parks': NationalPark.objects.filter(
            is_active=True
        ).count(),

        'total_activities': Activity.objects.count(),

        'active_activities': Activity.objects.filter(
            is_active=True
        ).count(),

        'total_visit_slots': VisitSlot.objects.count(),

        'total_visitors': VisitorProfile.objects.filter(
            role='VISITOR'
        ).count(),

        'total_bookings': Booking.objects.count(),

        'pending_bookings': Booking.objects.filter(
            status='PENDING'
        ).count(),

        'confirmed_bookings': Booking.objects.filter(
            status='CONFIRMED'
        ).count(),

        'cancelled_bookings': Booking.objects.filter(
            status='CANCELLED'
        ).count(),

        'rejected_bookings': Booking.objects.filter(
            status='REJECTED'
        ).count(),

        'total_payments': Payment.objects.count(),

        'successful_payments': Payment.objects.filter(
            status='SUCCESSFUL'
        ).count(),

        'total_revenue': (
            Payment.objects.filter(
                status='SUCCESSFUL'
            ).aggregate(total=Sum('amount'))['total'] or 0
        ),

        'total_permits': Permit.objects.count(),

        'active_permits': Permit.objects.filter(
            status='ACTIVE'
        ).count(),

        'used_permits': Permit.objects.filter(
            status='USED'
        ).count(),

        'today_bookings': Booking.objects.filter(
            created_at__date=today
        ).count(),
    })


# =========================================================
# 2. NATIONAL PARK MANAGEMENT
# =========================================================

@api_view(['GET', 'POST'])
@permission_classes([IsRanger])
def ranger_parks(request):

    if request.method == 'GET':
        parks = NationalPark.objects.all().order_by('name')

        serializer = NationalParkSerializer(
            parks,
            many=True
        )

        return Response(serializer.data)

    serializer = NationalParkSerializer(
        data=request.data
    )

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


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsRanger])
def ranger_park_detail(request, park_id):

    park = get_object_or_404(
        NationalPark,
        id=park_id
    )

    if request.method == 'GET':
        serializer = NationalParkSerializer(park)
        return Response(serializer.data)

    if request.method == 'PATCH':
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

    # Soft deletion: retain historical bookings and permits.
    park.is_active = False
    park.save(update_fields=['is_active'])

    return Response({
        'message': 'National park deactivated successfully.'
    })


# =========================================================
# 3. ACTIVITY MANAGEMENT
# =========================================================

@api_view(['GET', 'POST'])
@permission_classes([IsRanger])
def ranger_activities(request):

    if request.method == 'GET':
        activities = Activity.objects.select_related(
            'park'
        ).all().order_by('name')

        serializer = ActivitySerializer(
            activities,
            many=True
        )

        return Response(serializer.data)

    serializer = ActivitySerializer(
        data=request.data
    )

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


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsRanger])
def ranger_activity_detail(request, activity_id):

    activity = get_object_or_404(
        Activity,
        id=activity_id
    )

    if request.method == 'GET':
        return Response(
            ActivitySerializer(activity).data
        )

    if request.method == 'PATCH':
        serializer = ActivitySerializer(
            activity,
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

    activity.is_active = False
    activity.save(update_fields=['is_active'])

    return Response({
        'message': 'Activity deactivated successfully.'
    })


# =========================================================
# 4. VISIT SLOT MANAGEMENT
# =========================================================

@api_view(['GET', 'POST'])
@permission_classes([IsRanger])
def ranger_visit_slots(request):

    if request.method == 'GET':
        slots = VisitSlot.objects.select_related(
            'activity',
            'activity__park'
        ).all().order_by('-visit_date')

        serializer = VisitSlotSerializer(
            slots,
            many=True
        )

        return Response(serializer.data)

    serializer = VisitSlotSerializer(
        data=request.data
    )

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


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsRanger])
def ranger_visit_slot_detail(request, slot_id):

    slot = get_object_or_404(
        VisitSlot,
        id=slot_id
    )

    if request.method == 'GET':
        return Response(
            VisitSlotSerializer(slot).data
        )

    if request.method == 'PATCH':
        serializer = VisitSlotSerializer(
            slot,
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

    # Retain historical booking references.
    slot.is_active = False
    slot.save(update_fields=['is_active'])

    return Response({
        'message': 'Visit slot deactivated successfully.'
    })


# =========================================================
# 5. BOOKING MANAGEMENT
# =========================================================

@api_view(['GET'])
@permission_classes([IsRanger])
def ranger_bookings(request):

    bookings = Booking.objects.select_related(
        'visitor',
        'visit_slot',
        'visit_slot__activity',
        'visit_slot__activity__park'
    ).all().order_by('-created_at')

    booking_status = request.query_params.get('status')

    if booking_status:
        bookings = bookings.filter(
            status=booking_status.upper()
        )

    search = request.query_params.get('search')

    if search:
        bookings = bookings.filter(
            Q(visitor__full_name__icontains=search)
            | Q(visitor__email__icontains=search)
            | Q(booking_reference__icontains=search)
            | Q(visit_slot__activity__park__name__icontains=search)
        )

    serializer = BookingSerializer(
        bookings,
        many=True
    )

    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsRanger])
def ranger_booking_detail(request, booking_id):

    booking = get_object_or_404(
        Booking.objects.select_related(
            'visitor',
            'visit_slot',
            'visit_slot__activity',
            'visit_slot__activity__park'
        ),
        id=booking_id
    )

    serializer = BookingSerializer(booking)

    return Response(serializer.data)


@api_view(['PATCH'])
@permission_classes([IsRanger])
def ranger_update_booking_status(request, booking_id):

    new_status = request.data.get('status', '').upper()

    allowed_statuses = [
        'CONFIRMED',
        'REJECTED',
        'CANCELLED',
    ]

    if new_status not in allowed_statuses:
        return Response({
            'error': 'Invalid booking status.',
            'allowed_statuses': allowed_statuses,
        }, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():

        booking = get_object_or_404(
            Booking.objects.select_for_update(),
            id=booking_id
        )

        if booking.status != 'PENDING':
            return Response({
                'error': 'Only pending bookings can be reviewed.'
            }, status=status.HTTP_400_BAD_REQUEST)

        if new_status == 'CONFIRMED':
            has_successful_payment = Payment.objects.filter(
                booking=booking,
                status='SUCCESSFUL'
            ).exists()

            if not has_successful_payment:
                return Response({
                    'error': (
                        'This booking cannot be confirmed '
                        'until payment is successful.'
                    )
                }, status=status.HTTP_400_BAD_REQUEST)

        booking.status = new_status
        booking.save(update_fields=['status', 'updated_at'])

    return Response({
        'message': 'Booking status updated successfully.',
        'booking_id': booking.id,
        'status': booking.status,
    })


# =========================================================
# 6. PAYMENT MONITORING
# =========================================================

@api_view(['GET'])
@permission_classes([IsRanger])
def ranger_payments(request):

    payments = Payment.objects.select_related(
        'booking',
        'booking__visitor',
        'booking__visit_slot',
        'booking__visit_slot__activity',
        'booking__visit_slot__activity__park'
    ).all().order_by('-created_at')

    payment_status = request.query_params.get('status')

    if payment_status:
        payments = payments.filter(
            status=payment_status.upper()
        )

    search = request.query_params.get('search')

    if search:
        payments = payments.filter(
            Q(transaction_reference__icontains=search)
            | Q(booking__visitor__full_name__icontains=search)
            | Q(booking__visitor__email__icontains=search)
            | Q(booking__booking_reference__icontains=search)
        )

    serializer = PaymentSerializer(
        payments,
        many=True
    )

    return Response(serializer.data)


# =========================================================
# 7. PERMIT MANAGEMENT
# =========================================================

@api_view(['GET'])
@permission_classes([IsRanger])
def ranger_permits(request):

    permits = Permit.objects.select_related(
        'park',
        'visitor',
        'booking'
    ).all().order_by('-issued_at')

    permit_status = request.query_params.get('status')

    if permit_status:
        permits = permits.filter(
            status=permit_status.upper()
        )

    search = request.query_params.get('search')

    if search:
        permits = permits.filter(
            Q(permit_number__icontains=search)
            | Q(visitor__full_name__icontains=search)
            | Q(visitor__email__icontains=search)
            | Q(park__name__icontains=search)
        )

    serializer = PermitSerializer(
        permits,
        many=True
    )

    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsRanger])
def ranger_permit_detail(request, permit_id):

    permit = get_object_or_404(
        Permit.objects.select_related(
            'park',
            'visitor',
            'booking'
        ),
        id=permit_id
    )

    return Response(
        PermitSerializer(permit).data
    )


@api_view(['PATCH'])
@permission_classes([IsRanger])
def ranger_update_permit_status(request, permit_id):

    new_status = request.data.get('status', '').upper()

    allowed_statuses = [
        'ACTIVE',
        'USED',
        'REVOKED',
        'EXPIRED',
    ]

    if new_status not in allowed_statuses:
        return Response({
            'error': 'Invalid permit status.',
            'allowed_statuses': allowed_statuses,
        }, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():

        permit = get_object_or_404(
            Permit.objects.select_for_update(),
            id=permit_id
        )

        # Used, revoked and expired permits are final.
        if permit.status in ['USED', 'REVOKED', 'EXPIRED']:
            return Response({
                'error': 'This permit can no longer be changed.'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Prevent unnecessary updates.
        if permit.status == new_status:
            return Response({
                'message': 'Permit already has this status.',
                'permit_number': str(permit.permit_number),
                'status': permit.status,
            }, status=status.HTTP_200_OK)

        permit.status = new_status
        permit.save(update_fields=['status'])

    return Response({
        'message': 'Permit status updated successfully.',
        'permit_number': str(permit.permit_number),
        'status': permit.status,
    }, status=status.HTTP_200_OK)



# =========================================================
# 8. VISITOR MANAGEMENT
# =========================================================

@api_view(['GET'])
@permission_classes([IsRanger])
def ranger_visitors(request):

    visitors = VisitorProfile.objects.filter(
        role='VISITOR'
    ).order_by('-created_at')

    search = request.query_params.get('search')

    if search:
        visitors = visitors.filter(
            Q(full_name__icontains=search)
            | Q(email__icontains=search)
            | Q(phone__icontains=search)
        )

    serializer = RangerVisitorSerializer(
    visitors,
    many=True
)

    return Response(serializer.data)


# =========================================================
# 9. MONTHLY ANALYTICS
# =========================================================

@api_view(['GET'])
@permission_classes([IsRanger])
def ranger_analytics(request):

    monthly_bookings = (
        Booking.objects
        .values('created_at__year', 'created_at__month')
        .annotate(total=Count('id'))
        .order_by('created_at__year', 'created_at__month')
    )

    monthly_permits = (
        Permit.objects
        .values('issued_at__year', 'issued_at__month')
        .annotate(total=Count('id'))
        .order_by('issued_at__year', 'issued_at__month')
    )

    park_statistics = (
        Permit.objects
        .values('park__name')
        .annotate(
            total_permits=Count('id'),
            total_visitors=Sum('visitors')
        )
        .order_by('-total_permits')
    )

    payment_summary = (
        Payment.objects
        .filter(status='SUCCESSFUL')
        .values('currency')
        .annotate(
            total_transactions=Count('id'),
            total_revenue=Sum('amount')
        )
    )

    return Response({
        'monthly_bookings': list(monthly_bookings),
        'monthly_permits': list(monthly_permits),
        'park_statistics': list(park_statistics),
        'payment_summary': list(payment_summary),
    })
