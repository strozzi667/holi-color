import uuid

from django.db import migrations, models
import django.core.validators
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [

        migrations.CreateModel(
            name="Reservation",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID"
                    )
                ),
                (
                    "numero",
                    models.UUIDField(
                        default=uuid.uuid4,
                        editable=False,
                        unique=True
                    )
                ),
                (
                    "nom_complet",
                    models.CharField(max_length=150)
                ),
                (
                    "type_billet",
                    models.CharField(
                        max_length=20,
                        choices=[
                            ("individuel", "Billet individuel"),
                            ("couple", "Billet couple"),
                        ]
                    )
                ),
                ("adresse", models.TextField()),
                (
                    "whatsapp",
                    models.CharField(
                        max_length=20,
                        validators=[
                            django.core.validators.MinLengthValidator(9)
                        ]
                    )
                ),
                (
                    "montant",
                    models.DecimalField(
                        max_digits=8,
                        decimal_places=2
                    )
                ),
                (
                    "code_acces",
                    models.CharField(
                        max_length=128,
                        blank=True
                    )
                ),
                (
                    "statut",
                    models.CharField(
                        max_length=20,
                        choices=[
                            ("en_attente", "En attente"),
                            ("confirmee", "Confirmée"),
                            ("annulee", "Annulée"),
                        ],
                        default="en_attente"
                    )
                ),
                (
                    "date_reservation",
                    models.DateTimeField(auto_now_add=True)
                ),
            ],
        ),

        migrations.CreateModel(
            name="Paiement",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID"
                    )
                ),
                (
                    "reference",
                    models.CharField(
                        max_length=100,
                        blank=True
                    )
                ),
                (
                    "methode",
                    models.CharField(
                        max_length=50,
                        blank=True
                    )
                ),
                (
                    "statut",
                    models.CharField(
                        max_length=20,
                        choices=[
                            ("en_attente", "En attente"),
                            ("confirme", "Confirmé"),
                            ("refuse", "Refusé"),
                        ],
                        default="en_attente"
                    )
                ),
                (
                    "date_paiement",
                    models.DateTimeField(
                        null=True,
                        blank=True
                    )
                ),
                (
                    "reservation",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="paiement",
                        to="billetterie.reservation"
                    )
                ),
            ],
        ),

        migrations.CreateModel(
            name="Billet",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID"
                    )
                ),
                (
                    "numero",
                    models.UUIDField(
                        default=uuid.uuid4,
                        unique=True,
                        editable=False
                    )
                ),
                (
                    "qr_code",
                    models.ImageField(
                        upload_to="billets/qr_codes/",
                        blank=True,
                        null=True
                    )
                ),
                ("valide", models.BooleanField(default=False)),
                ("utilise", models.BooleanField(default=False)),
                (
                    "date_validation",
                    models.DateTimeField(
                        null=True,
                        blank=True
                    )
                ),
                (
                    "reservation",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="billets",
                        to="billetterie.reservation"
                    )
                ),
            ],
        ),
    ]