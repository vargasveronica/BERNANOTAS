
from django import forms
from .models import Estudiante


class EstudianteForm(forms.ModelForm):

    class Meta:
        model = Estudiante

        fields = [
            'nombres',
            'apellidos',
            'cedula',
            'correo',
            'curso',
            'activo'
        ]

        widgets = {
            'nombres': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese los nombres'
            }),

            'apellidos': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese los apellidos'
            }),

            'cedula': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese los 10 dígitos',
                'maxlength': '10'
            }),

            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'correo@ejemplo.com'
            }),

            'curso': forms.Select(attrs={
                'class': 'form-control'
            }),

            'activo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

    def clean_cedula(self):
        cedula = self.cleaned_data.get('cedula')

        if not cedula or not cedula.isdigit() or len(cedula) != 10:
            raise forms.ValidationError(
                'La cédula debe contener exactamente 10 números.'
            )

        return cedula
