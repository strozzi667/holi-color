from django.contrib import admin

from .models import Reservation, Paiement, Billet
from .admin_site import holi_admin_site


class PaiementInline(admin.StackedInline):
    model = Paiement
    extra = 0


class BilletInline(admin.TabularInline):
    model = Billet
    extra = 0
    readonly_fields = (
        "numero",
        "qr_code",
        "utilise",
        "date_validation",
    )


class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "nom_complet",
        "type_billet",
        "montant",
        "whatsapp",
        "statut",
        "date_reservation",
    )

    list_filter = (
        "type_billet",
        "statut",
        "date_reservation",
    )

    search_fields = (
        "nom_complet",
        "whatsapp",
        "numero",
    )

    readonly_fields = (
        "numero",
        "date_reservation",
    )

    inlines = (
        PaiementInline,
        BilletInline,
    )


class PaiementAdmin(admin.ModelAdmin):
    list_display = (
        "reservation",
        "methode",
        "reference",
        "statut",
        "date_paiement",
    )

    list_filter = (
        "statut",
        "methode",
    )

    search_fields = (
        "reservation__nom_complet",
        "reference",
    )


class BilletAdmin(admin.ModelAdmin):
    list_display = (
        "numero",
        "reservation",
        "valide",
        "utilise",
        "date_validation",
    )

    list_filter = (
        "valide",
        "utilise",
    )

    search_fields = (
        "numero",
        "reservation__nom_complet",
    )

    readonly_fields = (
        "numero",
        "qr_code",
    )


holi_admin_site.register(Reservation, ReservationAdmin)
holi_admin_site.register(Paiement, PaiementAdmin)
holi_admin_site.register(Billet, BilletAdmin)