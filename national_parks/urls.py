# from django.contrib import admin
# from django.urls import path,
# include

# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('',
# include('members.urls')),
#     # path('admin/', admin.site.urls),
# ]


from django.urls import path
from . import views

urlpatterns = [
    path('', views.main, name='main'),
    path('members/', views.members, name='members'),
    path('members/details/<int:id>', views.details, name='details'),
    path('testing/', views.testing, name='testing'),
    path('register/', views.register, name='register'),
    path('login/', views.visitor_login, name='login'),
    path('logout/', views.visitor_logout, name='logout'),
    path('dashboard/', views.visitor_dashboard, name='dashboard'),
    path('parks/<slug:slug>/', views.park_detail, name='park_detail'),

    path(
    'activities/<int:activity_id>/book/',
    views.activity_booking,
    name='activity_booking'
),
    path(
    'ranger/dashboard/',
    views.ranger_dashboard,
    name='ranger_dashboard'
),
    path('ranger/login/', views.ranger_login, name='ranger_login'),
    path(
    'payment/<int:booking_id>/',
    views.payment_page,
    name='payment_page'
),
]
# urlpatterns = [
#     path('', views.members,
# name = 'members'),
#     path('details/<int:id>', views.details, name='details'),
# ]

# urlpatterns = [
#     path('members/', views.members, name='members'),
#     path('members/details/<int:id>', views.details, name='details'),
# ]
