from django.urls import path
from . import views

app_name = "billetterie"

urlpatterns = [

    # =========================================
    # ESPACE PUBLIC
    # =========================================

    path("", views.home, name="accueil"),

    path(
        "reservation/",
        views.reserver,
        name="reserver"
    ),

    path(
        "retrouver-mon-billet/",
        views.retrouver,
        name="retrouver"
    ),

    path(
        "mon-espace/",
        views.espace_client,
        name="espace_client"
    ),

    path(
        "mon-espace/paiement/<uuid:reference>/",
        views.declarer_paiement,
        name="declarer_paiement"
    ),

    path(
        "deconnexion-client/",
        views.quitter_espace,
        name="quitter_espace"
    ),

    # =========================================
    # ADMINISTRATION — TABLEAU DE BORD
    # =========================================

    path(
        "gestion/",
        views.dashboard,
        name="dashboard"
    ),

    # =========================================
    # ADMINISTRATION — RÉSERVATIONS
    # =========================================

    path(
        "gestion/reservations/",
        views.liste_reservations,
        name="reservations"
    ),

    path(
        "gestion/annuler/<uuid:reference>/",
        views.annuler_reservation,
        name="annuler_reservation"
    ),

    # =========================================
    # ADMINISTRATION — PAIEMENTS
    # =========================================

    path(
        "gestion/paiements/",
        views.liste_paiements,
        name="paiements"
    ),

    path(
        "gestion/paiements/<int:pk>/confirmer/",
        views.confirmer_paiement,
        name="confirmer_paiement"
    ),

    path(
        "gestion/paiements/<int:pk>/refuser/",
        views.refuser_paiement,
        name="refuser_paiement"
    ),

    # =========================================
    # ADMINISTRATION — BILLETS
    # =========================================

    path(
        "gestion/billets/",
        views.liste_billets,
        name="billets"
    ),

    # =========================================
    # ADMINISTRATION — SCANNER QR
    # =========================================

    path(
        "gestion/scanner/",
        views.scanner,
        name="scanner"
    ),

    path(
        "gestion/verifier-qr/",
        views.verifier_qr,
        name="verifier_qr"
    ),
]