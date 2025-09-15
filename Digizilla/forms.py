from django import forms
from django.forms.widgets import CheckboxSelectMultiple
from .models import DigizillaEmployee, Country, Company, Customer, Tag

class DigizillaEmployeeForm(forms.ModelForm):
    class Meta:
        model = DigizillaEmployee
        fields = ['name', 'gender', 'country', 'joining_date', 'company', 'tags', 'customers', 'notes', 'comments']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter employee name',
                'required': True
            }),
            'gender': forms.Select(attrs={
                'class': 'form-control'
            }),
            'country': forms.Select(attrs={
                'class': 'form-control'
            }),
            'joining_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'company': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'tags': CheckboxSelectMultiple(attrs={
                'class': 'form-check-input'
            }),
            'customers': CheckboxSelectMultiple(attrs={
                'class': 'form-check-input'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Enter detailed notes about the employee...'
            }),
            'comments': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter comments about the employee...'
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make name and company required
        self.fields['name'].required = True
        self.fields['company'].required = True
        
        # Add empty option for optional fields
        self.fields['gender'].empty_label = "Select Gender"
        self.fields['country'].empty_label = "Select Country"
        self.fields['company'].empty_label = "Select Company"
