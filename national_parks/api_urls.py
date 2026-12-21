
from django.urls import path
from . import api_views
from . import ranger_api_views
urlpatterns = [
    # Public endpoints
    path('parks/', api_views.park_list, name='api_park_list'),
    path('activities/', api_views.activity_list, name='api_activity_list'),
    path('visit-slots/', api_views.visit_slot_list, name='api_visit_slot_list'),

    # Visitor profile
    path(
        'visitor-profile/',
        api_views.create_visitor_profile,
        name='api_create_visitor_profile'
    ),
    path(
        'my-profile/',
        api_views.my_visitor_profile,
        name='api_my_visitor_profile'
    ),

    # National park management
    path('parks/create/', api_views.create_park, name='api_create_park'),
    path(
        'parks/<int:park_id>/update/',
        api_views.update_park,
        name='api_update_park'
    ),
    path(
        'parks/<int:park_id>/delete/',
        api_views.delete_park,
        name='api_delete_park'
    ),

    # Visitor bookings, payments and permits
    path('bookings/', api_views.my_bookings, name='api_my_bookings'),
    path('payments/', api_views.my_payments, name='api_my_payments'),
    path('permits/', api_views.my_permits, name='api_my_permits'),
    path(
        'permits/<int:permit_id>/',
        api_views.permit_detail,
        name='api_permit_detail'
    ),

    # Ranger analytics
    path(
        'analytics/monthly-permits/',
        api_views.monthly_permit_analytics,
        name='monthly_permit_analytics'
    ),

    # Authentication and roles
    path(
        'account-role/',
        api_views.account_role,
        name='api_account_role'
    ),


# RANGER DASHBOARD
path(
    'ranger/dashboard-stats/',
    ranger_api_views.ranger_dashboard_stats,
    name='ranger_dashboard_stats'
),

# NATIONAL PARK MANAGEMENT
path(
    'ranger/parks/',
    ranger_api_views.ranger_parks,
    name='ranger_parks'
),
path(
    'ranger/parks/<int:park_id>/',
    ranger_api_views.ranger_park_detail,
    name='ranger_park_detail'
),

# ACTIVITY MANAGEMENT
path(
    'ranger/activities/',
    ranger_api_views.ranger_activities,
    name='ranger_activities'
),
path(
    'ranger/activities/<int:activity_id>/',
    ranger_api_views.ranger_activity_detail,
    name='ranger_activity_detail'
),

# VISIT SLOT MANAGEMENT
path(
    'ranger/visit-slots/',
    ranger_api_views.ranger_visit_slots,
    name='ranger_visit_slots'
),
path(
    'ranger/visit-slots/<int:slot_id>/',
    ranger_api_views.ranger_visit_slot_detail,
    name='ranger_visit_slot_detail'
),

# BOOKING MANAGEMENT
path(
    'ranger/bookings/',
    ranger_api_views.ranger_bookings,
    name='ranger_bookings'
),
path(
    'ranger/bookings/<int:booking_id>/',
    ranger_api_views.ranger_booking_detail,
    name='ranger_booking_detail'
),
path(
    'ranger/bookings/<int:booking_id>/status/',
    ranger_api_views.ranger_update_booking_status,
    name='ranger_update_booking_status'
),

# PAYMENT MONITORING
path(
    'ranger/payments/',
    ranger_api_views.ranger_payments,
    name='ranger_payments'
),

# PERMIT MANAGEMENT
path(
    'ranger/permits/',
    ranger_api_views.ranger_permits,
    name='ranger_permits'
),
path(
    'ranger/permits/<int:permit_id>/',
    ranger_api_views.ranger_permit_detail,
    name='ranger_permit_detail'
),
path(
    'ranger/permits/<int:permit_id>/status/',
    ranger_api_views.ranger_update_permit_status,
    name='ranger_update_permit_status'
),

# VISITOR MANAGEMENT
path(
    'ranger/visitors/',
    ranger_api_views.ranger_visitors,
    name='ranger_visitors'
),

# ANALYTICS
path(
    'ranger/analytics/',
    ranger_api_views.ranger_analytics,
    name='ranger_analytics'
),

]
