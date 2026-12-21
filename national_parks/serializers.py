
from rest_framework import serializers

from .models import (
    VisitorProfile,
    NationalPark,
    Activity,
    VisitSlot,
    Booking,
    Payment,
    Permit,
)


class NationalParkSerializer(serializers.ModelSerializer):

    class Meta:
        model = NationalPark
        fields = '__all__'
        read_only_fields = ('id', 'created_at')


class ActivitySerializer(serializers.ModelSerializer):

    park_name = serializers.CharField(
        source='park.name',
        read_only=True
    )

    class Meta:
        model = Activity
        fields = '__all__'
        read_only_fields = ('id',)


class VisitSlotSerializer(serializers.ModelSerializer):

    activity_name = serializers.CharField(
        source='activity.name',
        read_only=True
    )

    park_name = serializers.CharField(
        source='activity.park.name',
        read_only=True
    )

    class Meta:
        model = VisitSlot
        fields = '__all__'
        read_only_fields = ('id',)


class VisitorProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = VisitorProfile
        fields = (
            'id',
            'supabase_uid',
            'full_name',
            'email',
            'phone',
            'nationality',
            'visitor_category',
            'role',
            'created_at',
        )

        read_only_fields = (
            'id',
            'supabase_uid',
            'email',
            'role',
            'created_at',
        )

class RangerVisitorSerializer(serializers.ModelSerializer):

    class Meta:
        model = VisitorProfile
        fields = (
            'id',
            'full_name',
            'email',
            'phone',
            'nationality',
            'visitor_category',
            'role',
            'created_at',
        )

        read_only_fields = fields





class BookingSerializer(serializers.ModelSerializer):

    visitor_name = serializers.CharField(
        source='visitor.full_name',
        read_only=True
    )

    visit_activity = serializers.CharField(
        source='visit_slot.activity.name',
        read_only=True
    )

    visit_date = serializers.DateField(
        source='visit_slot.visit_date',
        read_only=True
    )

    park_name = serializers.CharField(
        source='visit_slot.activity.park.name',
        read_only=True
    )

    class Meta:
        model = Booking
        fields = '__all__'

        read_only_fields = (
            'id',
            'visitor',
            'booking_reference',
            'total_amount',
            'status',
            'created_at',
            'updated_at',
        )


class PaymentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Payment
        fields = '__all__'

        read_only_fields = (
            'id',
            'booking',
            'amount',
            'currency',
            'status',
            'transaction_reference',
            'created_at',
            'paid_at',
        )


class PermitSerializer(serializers.ModelSerializer):

    park_name = serializers.CharField(
        source='park.name',
        read_only=True
    )

    visitor_name = serializers.CharField(
        source='visitor.full_name',
        read_only=True
    )

    class Meta:
        model = Permit
        fields = '__all__'

        read_only_fields = (
            'id',
            'permit_number',
            'issued_at',
            'status',
        )
