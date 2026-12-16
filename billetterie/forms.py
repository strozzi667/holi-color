from django import forms
from .models import Reservation, Paiement


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ["nom_complet", "type_billet", "adresse", "whatsapp"]
        widgets = {
            "nom_complet": forms.TextInput(attrs={
                "placeholder": "Nom et prénom"
            }),
            "type_billet": forms.Select(),
            "adresse": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Commune, quartier, avenue, numéro..."
            }),
            "whatsapp": forms.TextInput(attrs={
                "placeholder": "+243 ...",
                "inputmode": "tel"
            }),
        }

    def clean_whatsapp(self):
        value = self.cleaned_data["whatsapp"].strip()
        digits = "".join(ch for ch in value if ch.isdigit())

        if len(digits) < 9:
            raise forms.ValidationError(
                "Entre un numéro WhatsApp valide."
            )

        return value


class LookupForm(forms.Form):
    whatsapp = forms.CharField(
        label="Numéro WhatsApp",
        max_length=30,
        widget=forms.TextInput(attrs={
            "placeholder": "+243 ...",
            "inputmode": "tel"
        })
    )

    code = forms.CharField(
        label="Code personnel",
        max_length=8,
        min_length=8,
        widget=forms.PasswordInput(attrs={
            "placeholder": "8 chiffres",
            "inputmode": "numeric"
        })
    )


class PaymentReferenceForm(forms.ModelForm):
    class Meta:
        model = Paiement
        fields = ["methode", "reference"]
        widgets = {
            "methode": forms.TextInput(),
            "reference": forms.TextInput(attrs={
                "placeholder": "Référence de transaction"
            }),
        }