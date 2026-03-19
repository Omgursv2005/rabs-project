from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_booking, name='create_booking'),
    path('my/', views.my_bookings, name='my_bookings'),
    path('cancel/<int:pk>/', views.cancel_booking, name='cancel_booking'),
    path('manage/', views.manage_bookings, name='manage_bookings'),
    path('manage/<int:pk>/<str:action>/', views.booking_action, name='booking_action'),
    path('export-report/', views.export_bookings_pdf, name='export_bookings_pdf'),
]
