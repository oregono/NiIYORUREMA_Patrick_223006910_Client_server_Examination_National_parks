# from django.shortcuts import render
# from django.http import HttpResponse
# from django.template import loader

# def members(request):
#     template =loader.get_template('myfirst.html')
#     return HttpResponse(template.render())
#     # return HttpResponse("Hello Django!")

# from django.http import HttpResponse
# from django.template import loader
# from .models import Member

# def members(request):
#   template = loader.get_template('myfirst.html')
#   return HttpResponse(template.render())

# def members(request):
#   mymembers = Member.objects.all().values()
#   template = loader.get_template('all_members.html')
#   context = {
#     'mymembers': mymembers,
#   }
#   return HttpResponse(template.render(context, request))

# def details(request, id):
#   mymember = Member.objects.get(id=id)
#   template = loader.get_template('details.html')
#   context = {
#     'mymember': mymember,
#   }
#   return HttpResponse(template.render(context, request))
from .models import VisitorProfile
from django.contrib.auth.decorators import login_required
from .models import Member, Booking, Payment, Permit, NationalPark, Activity
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import logout
from django.views.decorators.http import require_POST
from django.contrib.auth import login
from django.contrib import messages
from django.shortcuts import render, redirect
from .forms import VisitorRegistrationForm
from django.http import HttpResponse
from django.template import loader
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404



def visitor_dashboard(request):
    return render(request, 'members/dashboard.html')


def members(request):
  mymembers = Member.objects.all().values()
  template = loader.get_template('all_members.html')
  context = {
    'mymembers': mymembers,
  }
  return HttpResponse(template.render(context, request))

def details(request, id):
  mymember = Member.objects.get(id=id)
  template = loader.get_template('details.html')
  context = {
    'mymember': mymember,
  }
  return HttpResponse(template.render(context, request))

def main(request):
    parks = NationalPark.objects.filter(
        is_active=True
    ).order_by('name')

    return render(
        request,
        'members/home.html',
        {'parks': parks}
    )

def park_detail(request, slug):
    park = get_object_or_404(
        NationalPark,
        slug=slug,
        is_active=True
    )

    activities = park.activities.filter(
        is_active=True
    )

    return render(
        request,
        'members/park_detail.html',
        {
            'park': park,
            'activities': activities
        }
    )

def activity_booking(request, activity_id):
    activity = get_object_or_404(
        Activity,
        id=activity_id,
        is_active=True,
        park__is_active=True
    )

    return render(
        request,
        'members/booking.html',
        {'activity': activity}
    )

def payment_page(request, booking_id):

    return render(
        request,
        'members/payment.html',
        {'booking_id': booking_id}
    )

def testing(request):
  mydata = Member.objects.all().order_by('-firstname').values()
  template = loader.get_template('template.html')
  context = {
    'cabbage': ['banana', 'Pome', 'Orange']
  }
  return HttpResponse(template.render(context, request))


def register(request):
    return render(
        request,
        'members/register.html',
        {
            'visitor_categories': VisitorProfile.VISITOR_CATEGORIES
        }
    )

def visitor_login(request):
    return render(request, 'members/login.html')

def ranger_login(request):
    return render(
        request,
        'members/ranger_login.html'
    )



@require_POST
def visitor_logout(request):

    logout(request)

    messages.success(
        request,
        "You have successfully logged out."
    )

    return redirect('main')


def ranger_dashboard(request):
    return render(
        request,
        'members/ranger_dashboard.html'
    )
# def testing(request):
#   template = loader.get_template('template.html')
#   context = {
#     'fruits': ['Its a mirancle', 'Banana', 'Cherry'],
#     'firstname': 'Oregono'
#   }
#   return HttpResponse(template.render(context, request))

# def testing(request):
#   mydata = Member.objects.all()
#   template = loader.get_template('template.html')
#   context = {
#     'mymembers': mydata,
#   }
#   return HttpResponse(template.render(context, request))