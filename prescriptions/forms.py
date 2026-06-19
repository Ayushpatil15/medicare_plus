"""Forms for prescriptions app."""
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit
from .models import Prescription


class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ('medicines', 'notes')
        widgets = {
            'medicines': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': 'e.g.\nAmoxicillin 500mg — 3 times daily for 7 days\nIbuprofen 400mg — as needed for pain',
            }),
            'notes': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Follow-up in 2 weeks, avoid alcohol, rest...',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'medicines',
            'notes',
            Submit('submit', 'Save Prescription', css_class='btn btn-success'),
        )
