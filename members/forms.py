# Visitor registration is now handled by Supabase Authentication.
# Django VisitorProfile records are created through the
# authenticated /api/visitor-profile/ endpoint.


from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import VisitorProfile


class VisitorRegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    phone = forms.CharField(
        max_length=20,
        required=True
    )

    nationality = forms.CharField(
        max_length=100,
        required=True
    )

    visitor_category = forms.ChoiceField(
        choices=VisitorProfile.VISITOR_CATEGORIES
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password1',
            'password2'
        ]

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError(
                "This email address is already registered."
            )

        return email

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)

        user.email = self.cleaned_data['email']

        if commit:
            user.save()

            VisitorProfile.objects.create(
                user=user,
                phone=self.cleaned_data['phone'],
                nationality=self.cleaned_data['nationality'],
                visitor_category=self.cleaned_data['visitor_category']
            )

        return user
