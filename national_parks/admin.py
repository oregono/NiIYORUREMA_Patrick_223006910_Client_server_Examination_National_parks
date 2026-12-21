
from django.contrib import admin

from .models import (
    Member,
    VisitorProfile,
    NationalPark,
    Activity,
    VisitSlot,
    Booking,
    Payment,
    Permit,
)


@admin.register(NationalPark)
class NationalParkAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'daily_limit', 'is_active')
    search_fields = ('name', 'location')
    list_filter = ('is_active',)



@admin.register(VisitorProfile)
class VisitorProfileAdmin(admin.ModelAdmin):
    list_display = (
        'full_name',
        'email',
        'phone',
        'nationality',
        'visitor_category',
        'role',
    )

    search_fields = ('full_name', 'email', 'phone', 'nationality')
    list_filter = ('visitor_category', 'role')

    readonly_fields = ('supabase_uid', 'email', 'created_at')

    fields = (
        'supabase_uid',
        'full_name',
        'email',
        'phone',
        'nationality',
        'visitor_category',
        'role',
        'created_at',
    )


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ('name', 'park', 'price', 'currency', 'is_active')
    search_fields = ('name', 'park__name')
    list_filter = ('park', 'is_active')


@admin.register(VisitSlot)
class VisitSlotAdmin(admin.ModelAdmin):
    list_display = (
        'activity',
        'visit_date',
        'start_time',
        'capacity',
        'is_active',
    )
    list_filter = ('visit_date', 'is_active')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'booking_reference',
        'visitor',
        'visit_slot',
        'visitor_count',
        'total_amount',
        'status',
    )
    search_fields = (
        'booking_reference',
        'visitor__full_name',
        'visitor__email',
    )
    list_filter = ('status', 'created_at')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'booking',
        'amount',
        'currency',
        'payment_method',
        'status',
    )
    list_filter = ('status', 'payment_method')


@admin.register(Permit)
class PermitAdmin(admin.ModelAdmin):
    list_display = (
        'permit_number',
        'park',
        'visitor',
        'visit_date',
        'visitors',
        'status',
    )
    search_fields = (
        'permit_number',
        'visitor__full_name',
        'visitor__email',
        'park__name',
    )
    list_filter = ('status', 'visit_date')


admin.site.register(Member)
