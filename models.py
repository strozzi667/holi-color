import uuid

from django.db import models
from django.core.validators import MinLengthValidator


class Reservation(models.Model):

    TYPE_CHOICES = [
        ("individuel", "Billet individuel"),
        ("couple", "Billet couple"),
    ]

    STATUT_CHOICES = [
        ("en_attente", "En attente"),
        ("confirmee", "Confirmée"),
        ("annulee", "Annulée"),
    ]

    numero = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True
    )

    nom_complet = models.CharField(max_length=150)

    type_billet = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES
    )

    adresse = models.TextField()

    whatsapp = models.CharField(
        max_length=20,
        validators=[MinLengthValidator(9)]
    )

    montant = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    code_acces = models.CharField(
        max_length=128,
        blank=True
    )

    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default="en_attente"
    )

    date_reservation = models.DateTimeField(auto_now_add=True)

    def nombre_places(self):
        return 2 if self.type_billet == "couple" else 1

    def __str__(self):
        return f"{self.nom_complet} - {self.get_type_billet_display()}"


class Paiement(models.Model):

    STATUT_CHOICES = [
        ("en_attente", "En attente"),
        ("confirme", "Confirmé"),
        ("refuse", "Refusé"),
    ]

    reservation = models.OneToOneField(
        Reservation,
        on_delete=models.CASCADE,
        related_name="paiement"
    )

    reference = models.CharField(max_length=100, blank=True)

    methode = models.CharField(max_length=50, blank=True)

    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default="en_attente"
    )

    date_paiement = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Paiement de {self.reservation.nom_complet}"


class Billet(models.Model):

    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.CASCADE,
        related_name="billets"
    )

    numero = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    qr_code = models.ImageField(
        upload_to="billets/qr_codes/",
        blank=True,
        null=True
    )

    valide = models.BooleanField(default=False)

    utilise = models.BooleanField(default=False)

    date_validation = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Billet {self.numero}"