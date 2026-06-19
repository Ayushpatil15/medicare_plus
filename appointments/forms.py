"""Forms for appointments app."""
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column, Submit, Field
from .models import Appointment


class BookAppointmentForm(forms.ModelForm):
    """Form for patients to book an appointment."""
    date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'min': ''}),
        help_text='Select a date to see available time slots.',
    )
    time_slot = forms.TimeField(
        widget=forms.Select(choices=[]),
        help_text='Available slots load after selecting a date.',
    )

    class Meta:
        model = Appointment
        fields = ('date', 'time_slot', 'reason')
        widgets = {
            'reason': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe your symptoms or reason for visit...'}),
        }

    def __init__(self, *args, doctor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.doctor = doctor
        import datetime
        self.fields['date'].widget.attrs['min'] = datetime.date.today().isoformat()
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'date',
            Field('time_slot', id='id_time_slot'),
            'reason',
            Submit('submit', 'Book Appointment', css_class='btn btn-primary w-100 mt-3'),
        )

    def clean(self):
        cleaned_data = super().clean()
        date = cleaned_data.get('date')
        time_slot = cleaned_data.get('time_slot')
        import datetime

        if date and date < datetime.date.today():
            raise forms.ValidationError('Appointment date cannot be in the past.')

        if date and time_slot and self.doctor:
            conflict = Appointment.objects.filter(
                doctor=self.doctor,
                date=date,
                time_slot=time_slot,
            ).exclude(status=Appointment.STATUS_CANCELLED)
            if self.instance.pk:
                conflict = conflict.exclude(pk=self.instance.pk)
            if conflict.exists():
                raise forms.ValidationError(
                    'This time slot is already booked. Please choose another slot.'
                )
        return cleaned_data


class AppointmentNotesForm(forms.ModelForm):
    """Doctor notes on an appointment."""
    class Meta:
        model = Appointment
        fields = ('notes',)
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Add clinical notes...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'notes',
            Submit('submit', 'Save Notes', css_class='btn btn-secondary'),
        )
