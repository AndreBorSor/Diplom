from django import forms
from .models import Machine, Maintenance, Complaint


class PublicSearchForm(forms.Form):
    factory_number = forms.CharField(
        label='Заводской номер',
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите заводской номер машины'
        })
    )


class MachineForm(forms.ModelForm):
    class Meta:
        model = Machine
        fields = '__all__'
        widgets = {
            'factory_number': forms.TextInput(attrs={'class': 'form-control'}),
            'machine_model': forms.Select(attrs={'class': 'form-control'}),
            'engine_model': forms.Select(attrs={'class': 'form-control'}),
            'engine_factory_number': forms.TextInput(attrs={'class': 'form-control'}),
            'transmission_model': forms.Select(attrs={'class': 'form-control'}),
            'transmission_factory_number': forms.TextInput(attrs={'class': 'form-control'}),
            'drive_axle_model': forms.Select(attrs={'class': 'form-control'}),
            'drive_axle_factory_number': forms.TextInput(attrs={'class': 'form-control'}),
            'steering_axle_model': forms.Select(attrs={'class': 'form-control'}),
            'steering_axle_factory_number': forms.TextInput(attrs={'class': 'form-control'}),
            'supply_contract': forms.TextInput(attrs={'class': 'form-control'}),
            'shipping_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'consignee': forms.TextInput(attrs={'class': 'form-control'}),
            'delivery_address': forms.TextInput(attrs={'class': 'form-control'}),
            'equipment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'client': forms.Select(attrs={'class': 'form-control'}),
            'service_company': forms.Select(attrs={'class': 'form-control'}),
        }


class MaintenanceForm(forms.ModelForm):
    class Meta:
        model = Maintenance
        fields = '__all__'
        widgets = {
            'machine': forms.Select(attrs={'class': 'form-control'}),
            'type': forms.Select(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'operating_time': forms.NumberInput(attrs={'class': 'form-control'}),
            'order_number': forms.TextInput(attrs={'class': 'form-control'}),
            'order_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'service_company': forms.Select(attrs={'class': 'form-control'}),
        }


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = '__all__'
        widgets = {
            'machine': forms.Select(attrs={'class': 'form-control'}),
            'failure_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'operating_time': forms.NumberInput(attrs={'class': 'form-control'}),
            'failure_node': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'recovery_method': forms.Select(attrs={'class': 'form-control'}),
            'spare_parts': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'recovery_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'service_company': forms.Select(attrs={'class': 'form-control'}),
        }