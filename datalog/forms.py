from django import forms
from .models import DataLog

class DataLogForm(forms.ModelForm):

    class Meta:
        model = DataLog
        fields = [
            'employee',
            'title',
            'log_type',
            'description',
            'status'
        ]

        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control'
            }),

            'title': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'employee': forms.Select(attrs={
                'class': 'form-select'
            }),

            'log_type': forms.Select(attrs={
                'class': 'form-select'
            }),

            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
        }