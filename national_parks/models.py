
from django.db import models
from django.core.validators import MinValueValidator
import uuid


# Keep the old model temporarily.
# We will remove it after migrating the old application.
class Member(models.Model):
    firstname = models.CharField(max_length=255)
    lastname = models.CharField(max_length=255)
    phone = models.IntegerField(null=True)
    joined_date = models.DateField(null=True)

    def __str__(self):
        return f"{self.firstname} {self.lastname}"


# 1. VISITOR PROFILE

class VisitorProfile(models.Model):

    VISITOR_CATEGORIES = [
        ('RWANDAN', 'Rwandan Citizen'),
        ('EAC', 'East African Citizen'),
        ('FOREIGN_RESIDENT', 'Foreign Resident'),
        ('INTERNATIONAL', 'International Visitor'),
    ]

    USER_ROLES = [
        ('VISITOR', 'Visitor'),
        ('RANGER', 'Ranger'),
    ]

    # Unique user ID provided by Supabase Auth
    supabase_uid = models.UUIDField(unique=True)

    full_name = models.CharField(max_length=200)

    email = models.EmailField(unique=True)

    phone = models.CharField(max_length=20)

    nationality = models.CharField(max_length=100)

    visitor_category = models.CharField(
        max_length=30,
        choices=VISITOR_CATEGORIES,
        default='INTERNATIONAL'
    )

    role = models.CharField(
        max_length=20,
        choices=USER_ROLES,
        default='VISITOR'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} ({self.role})"



# 2. NATIONAL PARK

class NationalPark(models.Model):

    name = models.CharField(
        max_length=200,
        unique=True
    )

    slug = models.SlugField(unique=True)

    daily_limit = models.PositiveIntegerField(
    validators=[MinValueValidator(1)]
)

    location = models.CharField(max_length=200)

    description = models.TextField()

    image_url = models.URLField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name



# 3. PARK ACTIVITY

class Activity(models.Model):

    park = models.ForeignKey(
        NationalPark,
        on_delete=models.CASCADE,
        related_name='activities'
    )

    name = models.CharField(max_length=200)

    description = models.TextField()

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    currency = models.CharField(max_length=3, default='RWF')

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.park.name}"



# 4. VISIT SLOT

class VisitSlot(models.Model):

    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name='visit_slots'
    )

    visit_date = models.DateField()

    start_time = models.TimeField(
        null=True,
        blank=True
    )

    capacity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.activity.name} - {self.visit_date}"



# 5. BOOKING

class Booking(models.Model):

    BOOKING_STATUS = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
        ('REJECTED', 'Rejected'),
    ]

    visitor = models.ForeignKey(
        VisitorProfile,
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    visit_slot = models.ForeignKey(
        'VisitSlot',
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    booking_reference = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    visitor_count = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=BOOKING_STATUS,
        default='PENDING'
    )

    special_requests = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.booking_reference)


# 6. PAYMENT

class Payment(models.Model):

    PAYMENT_METHODS = [
        ('MOBILE_MONEY', 'Mobile Money'),
        ('CARD', 'Bank Card'),
        ('BANK_TRANSFER', 'Bank Transfer'),
        ('CASH', 'Cash'),
    ]

    PAYMENT_STATUS = [
        ('PENDING', 'Pending'),
        ('SUCCESSFUL', 'Successful'),
        ('FAILED', 'Failed'),
        ('REFUNDED', 'Refunded'),
    ]

    booking = models.ForeignKey(
        Booking,
        on_delete=models.PROTECT,
        related_name='payments'
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    currency = models.CharField(
        max_length=3,
        default='RWF'
    )

    payment_method = models.CharField(
        max_length=30,
        choices=PAYMENT_METHODS
    )

    transaction_reference = models.CharField(
        max_length=200,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    paid_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['booking'],
                condition=models.Q(status='SUCCESSFUL'),
                name='unique_successful_payment_per_booking'
            )
        ]

    def __str__(self):
        return f"Payment for {self.booking.booking_reference}"


# 7. PERMIT

class Permit(models.Model):

    PERMIT_STATUS = [
        ('ACTIVE', 'Active'),
        ('USED', 'Used'),
        ('EXPIRED', 'Expired'),
        ('REVOKED', 'Revoked'),
    ]

    # Link the permit to the national park
    park = models.ForeignKey(
        NationalPark,
        on_delete=models.PROTECT,
        related_name='permits'
    )

    # Link the permit to the visitor
    visitor = models.ForeignKey(
        VisitorProfile,
        on_delete=models.PROTECT,
        related_name='permits'
    )

    # Link the permit to its original booking
    booking = models.OneToOneField(
        Booking,
        on_delete=models.PROTECT,
        related_name='permit'
    )

    visit_date = models.DateField()

    visitors = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    permit_number = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    issued_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=PERMIT_STATUS,
        default='ACTIVE'
    )

    def __str__(self):
        return str(self.permit_number)
