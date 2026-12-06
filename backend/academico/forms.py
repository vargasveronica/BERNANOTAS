
from django import forms
from .models import Estudiante, validar_cedula_ecuatoriana


# ==========================================
# FORMULARIO DE ESTUDIANTES
# ==========================================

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
                'maxlength': '10',
                'inputmode': 'numeric',
                'autocomplete': 'off'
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
        cedula = (
            self.cleaned_data.get('cedula') or ''
        ).strip()

        if not cedula:
            raise forms.ValidationError(
                'La cédula es obligatoria.'
            )

        validar_cedula_ecuatoriana(cedula)

        return cedula
