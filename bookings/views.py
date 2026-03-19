from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.mail import send_mail
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from bookings.forms import BookingForm
from bookings.models import Booking
from dashboard.models import ActivityLog
from resources.models import Resource

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    REPORTLAB_INSTALLED = True
except ImportError:
    REPORTLAB_INSTALLED = False


def is_admin(user):
    return user.is_staff


@login_required
def create_booking(request):
    if Resource.objects.count() == 0:
        Resource.objects.create(name='Main Conference Room', category='Room', description='A large conference room.', capacity=10, is_available=True)
        Resource.objects.create(name='Physics Lab', category='Lab', description='Lab for experiments.', capacity=20, is_available=True)
        Resource.objects.create(name='Projector', category='Equipment', description='Portable projector.', capacity=1, is_available=True)

    initial = {}
    if request.GET.get('resource'):
        initial['resource'] = request.GET.get('resource')

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.save()
            ActivityLog.objects.create(user=request.user, action='booking_created', description=f'Booking created for {booking.resource.name}')
            try:
                send_mail(
                    subject='Booking Request Received',
                    message=f'Hi {request.user.first_name or request.user.username}, your booking request for {booking.resource.name} on {booking.booking_date} has been received and is pending approval.',
                    from_email=None,
                    recipient_list=[request.user.email],
                    fail_silently=True,
                )
            except Exception:
                pass
            messages.success(request, 'Booking request submitted. You will get an email update when approved.')
            return redirect('my_bookings')
    else:
        form = BookingForm(initial=initial)

    resources = Resource.objects.all()
    return render(request, 'bookings/create_booking.html', {'form': form, 'resources': resources})


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-booking_date', '-start_time')
    return render(request, 'bookings/my_bookings.html', {'bookings': bookings})


@login_required
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if booking.status == 'Pending':
        booking.status = 'Rejected'
        booking.save()
        messages.success(request, 'Booking canceled.')
    else:
        messages.warning(request, 'Only pending bookings can be canceled.')
    return redirect('my_bookings')


@login_required
@user_passes_test(is_admin)
def manage_bookings(request):
    bookings = Booking.objects.all().order_by('-created_at')
    return render(request, 'bookings/manage_bookings.html', {'bookings': bookings})


@login_required
@user_passes_test(is_admin)
def booking_action(request, pk, action):
    booking = get_object_or_404(Booking, pk=pk)
    if action == 'approve':
        booking.status = 'Approved'
        booking.resource.is_available = False
        booking.resource.save()
        status_message = 'approved'
    elif action == 'reject':
        booking.status = 'Rejected'
        status_message = 'rejected'
    booking.save()

    # mark resource available if there are no other approved active bookings for it
    if action == 'reject':
        if not Booking.objects.filter(resource=booking.resource, status='Approved').exists():
            booking.resource.is_available = True
            booking.resource.save()

    ActivityLog.objects.create(user=request.user, action='booking_status_changed', description=f'{action.capitalize()} booking {booking.id}')
    user_email = booking.user.email
    if user_email:
        try:
            send_mail(
                subject=f'Booking {status_message.title()}',
                message=f'Your booking for {booking.resource.name} on {booking.booking_date} has been {status_message}.',
                from_email=None,
                recipient_list=[user_email],
                fail_silently=True,
            )
        except Exception:
            pass
    messages.success(request, f'Booking {action}ed successfully.')
    return redirect('manage_bookings')


@login_required
def export_bookings_pdf(request):
    bookings = Booking.objects.select_related('resource', 'user').order_by('booking_date', 'start_time')

    if not REPORTLAB_INSTALLED:
        messages.error(request, 'PDF export requires reportlab package. Install with pip install reportlab.')
        return redirect('manage_bookings')

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="booking_report.pdf"'

    p = canvas.Canvas(response, pagesize=letter)
    width, height = letter
    p.setFont('Helvetica-Bold', 16)
    p.drawString(40, height - 50, 'Resourcify Booking Report')
    p.setFont('Helvetica', 10)
    y = height - 80
    p.drawString(40, y, 'Generated by: ' + str(request.user.username))
    y -= 20
    p.drawString(40, y, 'Total bookings: ' + str(bookings.count()))
    y -= 30

    p.setFont('Helvetica-Bold', 12)
    p.drawString(40, y, 'Date')
    p.drawString(115, y, 'Resource')
    p.drawString(300, y, 'User')
    p.drawString(420, y, 'Status')
    y -= 18
    p.setFont('Helvetica', 10)

    for b in bookings:
        if y < 70:
            p.showPage()
            y = height - 50
            p.setFont('Helvetica-Bold', 12)
            p.drawString(40, y, 'Date')
            p.drawString(115, y, 'Resource')
            p.drawString(300, y, 'User')
            p.drawString(420, y, 'Status')
            y -= 18
            p.setFont('Helvetica', 10)

        p.drawString(40, y, b.booking_date.strftime('%Y-%m-%d'))
        p.drawString(115, y, b.resource.name[:18])
        p.drawString(300, y, b.user.username[:15])
        p.drawString(420, y, b.status)
        y -= 16

    p.showPage()
    p.save()
    return response
