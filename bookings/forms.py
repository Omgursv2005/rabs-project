from django import forms
from .models import Booking
from resources.models import Resource


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['resource', 'booking_date', 'start_time', 'end_time']
        widgets = {
            'booking_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'start_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'end_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['resource'].queryset = Resource.objects.all().order_by('name')
        self.fields['resource'].widget.attrs.update({'class': 'form-select'})

    def clean(self):
        cleaned_data = super().clean()
        resource = cleaned_data.get('resource')
        booking_date = cleaned_data.get('booking_date')
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if start_time and end_time and start_time >= end_time:
            raise forms.ValidationError('End time must be after start time.')

        if resource and booking_date and start_time and end_time:
            overlapping = Booking.objects.filter(
                resource=resource,
                booking_date=booking_date,
                status__in=['Pending', 'Approved'],
                start_time__lt=end_time,
                end_time__gt=start_time,
            )
            if overlapping.exists():
                raise forms.ValidationError('This resource is already booked for the selected time range.')

        return cleaned_data
