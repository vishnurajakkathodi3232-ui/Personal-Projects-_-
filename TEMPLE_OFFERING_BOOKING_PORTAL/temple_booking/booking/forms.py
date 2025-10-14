from django import forms
from .models import Booking, BIRTHSTAR_CHOICES, Offering  # Ensure Offering is imported

class BookingForm(forms.ModelForm):
    birthstar = forms.ChoiceField(
        choices=BIRTHSTAR_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    offerings = forms.ModelMultipleChoiceField(
        queryset=Offering.objects.none(),  # Prevent query issues on startup
        widget=forms.CheckboxSelectMultiple(),
        required=True
    )

    class Meta:
        model = Booking
        fields = ['name', 'email', 'birthstar', 'mobile', 'date', 'address', 'offerings']  # Removed 'status'
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),  # ✅ Email field
            'mobile': forms.TextInput(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if Offering.objects.exists():  # Prevent errors if no offerings exist
            self.fields['offerings'].queryset = Offering.objects.all()  # ✅ Load offerings dynamically
