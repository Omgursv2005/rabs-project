from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from django.contrib.auth.models import User
from resources.models import Resource
from bookings.models import Booking
from dashboard.models import ActivityLog


def home(request):
    return render(request, 'home.html', {
        'total_users': User.objects.count(),
        'total_resources': Resource.objects.count(),
        'total_bookings': Booking.objects.count(),
        'resources': Resource.objects.all()[:4],
    })


@login_required
def dashboard_view(request):
    total_users = User.objects.count()
    total_resources = Resource.objects.count()
    total_bookings = Booking.objects.count()
    approved_bookings = Booking.objects.filter(status='Approved').count()
    pending_bookings = Booking.objects.filter(status='Pending').count()
    rejected_bookings = Booking.objects.filter(status='Rejected').count()
    active_bookings = Booking.objects.filter(status='Approved').count()
    availability_percent = 0
    if total_resources > 0:
        available_resources = Resource.objects.filter(is_available=True).count()
        availability_percent = int((available_resources / total_resources) * 100)

    recent_bookings = Booking.objects.select_related('resource', 'user').order_by('-created_at')[:6]
    logs = ActivityLog.objects.order_by('-created_at')[:6]

    if request.user.is_staff:
        return render(request, 'dashboard/admin_dashboard.html', {
            'total_users': total_users,
            'total_resources': total_resources,
            'total_bookings': total_bookings,
            'approved_bookings': approved_bookings,
            'pending_bookings': pending_bookings,
            'rejected_bookings': rejected_bookings,
            'active_bookings': active_bookings,
            'availability_percent': availability_percent,
            'recent_bookings': recent_bookings,
            'logs': logs,
        })

    return render(request, 'dashboard/user_dashboard.html', {
        'total_users': total_users,
        'total_resources': total_resources,
        'total_bookings': total_bookings,
        'approved_bookings': approved_bookings,
        'pending_bookings': pending_bookings,
        'rejected_bookings': rejected_bookings,
        'active_bookings': active_bookings,
        'availability_percent': availability_percent,
        'recent_bookings': recent_bookings,
    })


@login_required
def calendar_view(request):
    bookings = Booking.objects.select_related('resource', 'user').order_by('booking_date', 'start_time')
    return render(request, 'dashboard/calendar.html', {'bookings': bookings})


def dashboard_view(request):
    total_users = User.objects.count()
    total_resources = Resource.objects.count()
    total_bookings = Booking.objects.count()
    approved_bookings = Booking.objects.filter(status='Approved').count()
    pending_bookings = Booking.objects.filter(status='Pending').count()
    rejected_bookings = Booking.objects.filter(status='Rejected').count()
    active_bookings = Booking.objects.filter(status='Approved').count()
    availability_percent = 0
    if total_resources > 0:
        available_resources = Resource.objects.filter(is_available=True).count()
        availability_percent = int((available_resources / total_resources) * 100)

    recent_bookings = Booking.objects.select_related('resource', 'user').order_by('-created_at')[:6]
    logs = ActivityLog.objects.order_by('-created_at')[:6]

    return render(request, 'dashboard/dashboard.html', {
        'total_users': total_users,
        'total_resources': total_resources,
        'total_bookings': total_bookings,
        'approved_bookings': approved_bookings,
        'pending_bookings': pending_bookings,
        'rejected_bookings': rejected_bookings,
        'active_bookings': active_bookings,
        'availability_percent': availability_percent,
        'recent_bookings': recent_bookings,
        'logs': logs,
    })


def calendar_view(request):
    bookings = Booking.objects.select_related('resource', 'user').order_by('booking_date', 'start_time')
    return render(request, 'dashboard/calendar.html', {'bookings': bookings})
