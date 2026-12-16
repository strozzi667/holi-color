import secrets

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.hashers import make_password, check_password
from django.db import transaction
from django.db.models import Sum, Count
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ReservationForm, LookupForm, PaymentReferenceForm
from .models import Reservation, Paiement, Billet
from .services import generer_qr_code


# =========================================================
# CONFIGURATION DE L'ÉVÉNEMENT
# =========================================================

EVENT_NAME = "HOLI COLOR — 3ᵉ ÉDITION"
EVENT_TAGLINE = "La couleur nous rassemble."
EVENT_DATE = "Date à annoncer"
EVENT_LOCATION = "Kinshasa, RDC"
ORGANIZER = "Équipe 667"

CAPACITE_MAXIMALE = 50


# =========================================================
# OUTILS DE CALCUL
# =========================================================

def places_occupees():
    """
    Compte les places réservées, confirmées ou en attente.
    Les réservations annulées ne sont pas comptabilisées.
    """
    reservations = Reservation.objects.exclude(statut="annulee")

    return sum(
        reservation.nombre_places()
        for reservation in reservations
    )


def places_restantes():
    return max(CAPACITE_MAXIMALE - places_occupees(), 0)


# =========================================================
# ESPACE PUBLIC
# =========================================================

def home(request):
    occupied = places_occupees()

    return render(request, "billetterie/home.html", {
        "event_name": EVENT_NAME,
        "event_tagline": EVENT_TAGLINE,
        "event_date": EVENT_DATE,
        "event_location": EVENT_LOCATION,
        "organizer": ORGANIZER,
        "places_occupees": occupied,
        "places_restantes": max(CAPACITE_MAXIMALE - occupied, 0),
    })


def reserver(request):
    if request.method == "POST":
        form = ReservationForm(request.POST)

        if form.is_valid():
            type_billet = form.cleaned_data["type_billet"]
            places_demandees = 2 if type_billet == "couple" else 1
            montant = "25.00" if type_billet == "couple" else "15.00"

            code = f"{secrets.randbelow(100_000_000):08d}"

            with transaction.atomic():
                reservations = (
                    Reservation.objects
                    .select_for_update()
                    .exclude(statut="annulee")
                )

                occupees = sum(
                    reservation.nombre_places()
                    for reservation in reservations
                )

                if occupees + places_demandees > CAPACITE_MAXIMALE:
                    form.add_error(
                        None,
                        "Les 50 places disponibles sont déjà réservées."
                    )

                    return render(
                        request,
                        "billetterie/reserver.html",
                        {"form": form}
                    )

                reservation = form.save(commit=False)
                reservation.montant = montant
                reservation.save()

                reservation.code_acces = make_password(code)
                reservation.save(update_fields=["code_acces"])

                Paiement.objects.create(
                    reservation=reservation,
                    statut="en_attente"
                )

                nombre_billets = places_demandees

                for _ in range(nombre_billets):
                    billet = Billet.objects.create(
                        reservation=reservation
                    )
                    generer_qr_code(billet)

            request.session["holi_last_reservation"] = str(
                reservation.numero
            )

            return render(
                request,
                "billetterie/succes.html",
                {
                    "reservation": reservation,
                    "code": code,
                }
            )

    else:
        form = ReservationForm()

    return render(
        request,
        "billetterie/reserver.html",
        {"form": form}
    )


def retrouver(request):
    form = LookupForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        phone = form.cleaned_data["whatsapp"].strip()
        code = form.cleaned_data["code"]

        candidates = (
            Reservation.objects
            .exclude(statut="annulee")
            .filter(whatsapp=phone)
            .order_by("-date_reservation")[:30]
        )

        if not candidates:
            digits = "".join(ch for ch in phone if ch.isdigit())

            if digits:
                candidates = (
                    Reservation.objects
                    .exclude(statut="annulee")
                    .filter(whatsapp__icontains=digits[-9:])
                    .order_by("-date_reservation")[:30]
                )

        for reservation in candidates:
            if check_password(
                code,
                getattr(reservation, "code_acces", "")
            ):
                request.session["holi_client_reservation"] = str(
                    reservation.numero
                )

                return redirect("billetterie:espace_client")

        form.add_error(
            None,
            "Numéro WhatsApp ou code personnel incorrect."
        )

    return render(
        request,
        "billetterie/retrouver.html",
        {"form": form}
    )


def espace_client(request):
    reference = request.session.get("holi_client_reservation")

    if not reference:
        return redirect("billetterie:retrouver")

    reservation = get_object_or_404(
        Reservation.objects
        .prefetch_related("billets")
        .select_related("paiement"),
        numero=reference
    )

    if reservation.statut == "annulee":
        request.session.pop("holi_client_reservation", None)
        messages.error(request, "Cette réservation a été annulée.")
        return redirect("billetterie:retrouver")

    return render(
        request,
        "billetterie/espace_client.html",
        {"reservation": reservation}
    )


@require_POST
def declarer_paiement(request, reference):
    reservation = get_object_or_404(
        Reservation,
        numero=reference
    )

    if reservation.statut == "annulee":
        messages.error(request, "Cette réservation est annulée.")
        return redirect("billetterie:retrouver")

    if request.session.get("holi_client_reservation") != str(
        reservation.numero
    ):
        return redirect("billetterie:retrouver")

    paiement = get_object_or_404(
        Paiement,
        reservation=reservation
    )

    if paiement.statut == "confirme":
        messages.info(request, "Ce paiement est déjà confirmé.")
        return redirect("billetterie:espace_client")

    form = PaymentReferenceForm(
        request.POST,
        instance=paiement
    )

    if form.is_valid():
        paiement = form.save(commit=False)
        paiement.statut = "en_attente"
        paiement.date_paiement = None
        paiement.save()

        messages.success(
            request,
            "Référence enregistrée. L'administration vérifiera ton paiement."
        )
    else:
        messages.error(
            request,
            "Vérifie le moyen de paiement et la référence."
        )

    return redirect("billetterie:espace_client")


def quitter_espace(request):
    request.session.pop("holi_client_reservation", None)
    return redirect("billetterie:retrouver")


# =========================================================
# ADMINISTRATION — TABLEAU DE BORD
# =========================================================

@staff_member_required
def dashboard(request):
    reservations = (
        Reservation.objects
        .select_related("paiement")
        .prefetch_related("billets")
        .order_by("-date_reservation")[:100]
    )

    occupied = places_occupees()

    paiements_confirmes = Paiement.objects.filter(
        statut="confirme"
    )

    chiffre_affaires = (
        paiements_confirmes.aggregate(
            total=Sum("reservation__montant")
        )["total"] or 0
    )

    return render(
        request,
        "billetterie/dashboard.html",
        {
            "reservations": reservations,
            "capacity": CAPACITE_MAXIMALE,
            "occupied": occupied,
            "available": max(CAPACITE_MAXIMALE - occupied, 0),

            "paid_count": paiements_confirmes.count(),
            "pending_count": Paiement.objects.filter(
                statut="en_attente"
            ).count(),
            "refused_count": Paiement.objects.filter(
                statut="refuse"
            ).count(),

            "checked_count": Billet.objects.filter(
                utilise=True
            ).count(),

            "total_reservations": Reservation.objects.exclude(
                statut="annulee"
            ).count(),

            "total_billets": Billet.objects.count(),
            "chiffre_affaires": chiffre_affaires,
        }
    )


# =========================================================
# ADMINISTRATION — RÉSERVATIONS
# =========================================================

@staff_member_required
def liste_reservations(request):
    reservations = (
        Reservation.objects
        .select_related("paiement")
        .prefetch_related("billets")
        .order_by("-date_reservation")
    )

    recherche = request.GET.get("q", "").strip()
    statut = request.GET.get("statut", "").strip()

    if recherche:
        reservations = reservations.filter(
            nom_complet__icontains=recherche
        ) | reservations.filter(
            whatsapp__icontains=recherche
        )

    if statut in ("en_attente", "confirmee", "annulee"):
        reservations = reservations.filter(statut=statut)

    return render(
        request,
        "billetterie/admin_reservations.html",
        {
            "reservations": reservations,
            "recherche": recherche,
            "statut_filtre": statut,
        }
    )


@staff_member_required
@require_POST
def annuler_reservation(request, reference):
    reservation = get_object_or_404(
        Reservation.objects.prefetch_related("billets"),
        numero=reference
    )

    if reservation.statut != "annulee":
        reservation.statut = "annulee"
        reservation.save(update_fields=["statut"])

        reservation.billets.update(valide=False)

        messages.success(request, "Réservation annulée.")

    return redirect("billetterie:dashboard")


# =========================================================
# ADMINISTRATION — PAIEMENTS
# =========================================================

@staff_member_required
def liste_paiements(request):
    paiements = (
        Paiement.objects
        .select_related("reservation")
        .order_by("-id")
    )

    statut = request.GET.get("statut", "").strip()

    if statut in ("en_attente", "confirme", "refuse"):
        paiements = paiements.filter(statut=statut)

    return render(
        request,
        "billetterie/admin_paiements.html",
        {
            "paiements": paiements,
            "statut_filtre": statut,
        }
    )


@staff_member_required
@require_POST
def confirmer_paiement(request, pk):
    with transaction.atomic():
        paiement = get_object_or_404(
            Paiement.objects
            .select_for_update()
            .select_related("reservation"),
            pk=pk
        )

        reservation = paiement.reservation

        if reservation.statut == "annulee":
            messages.error(
                request,
                "Impossible de confirmer le paiement : réservation annulée."
            )
            return redirect("billetterie:paiements")

        paiement.statut = "confirme"
        paiement.date_paiement = timezone.now()
        paiement.save(update_fields=["statut", "date_paiement"])

        reservation.statut = "confirmee"
        reservation.save(update_fields=["statut"])

        reservation.billets.update(valide=True)

    messages.success(
        request,
        f"Paiement de {reservation.nom_complet} confirmé. Billets validés."
    )

    return redirect("billetterie:paiements")


@staff_member_required
@require_POST
def refuser_paiement(request, pk):
    with transaction.atomic():
        paiement = get_object_or_404(
            Paiement.objects
            .select_for_update()
            .select_related("reservation"),
            pk=pk
        )

        reservation = paiement.reservation

        if paiement.statut == "confirme":
            messages.error(
                request,
                "Ce paiement est déjà confirmé. Il ne peut pas être refusé ici."
            )
            return redirect("billetterie:paiements")

        paiement.statut = "refuse"
        paiement.date_paiement = None
        paiement.save(update_fields=["statut", "date_paiement"])

        reservation.billets.update(valide=False)

    messages.warning(
        request,
        f"Paiement de {reservation.nom_complet} refusé. "
        "La réservation reste en attente."
    )

    return redirect("billetterie:paiements")


# =========================================================
# ADMINISTRATION — BILLETS
# =========================================================

@staff_member_required
def liste_billets(request):
    billets = (
        Billet.objects
        .select_related("reservation")
        .order_by("-id")
    )

    recherche = request.GET.get("q", "").strip()

    if recherche:
        billets = billets.filter(
            reservation__nom_complet__icontains=recherche
        )

    return render(
        request,
        "billetterie/admin_billets.html",
        {
            "billets": billets,
            "recherche": recherche,
        }
    )


# =========================================================
# ADMINISTRATION — SCANNER QR
# =========================================================

@staff_member_required
def scanner(request):
    return render(request, "billetterie/scanner.html")


@staff_member_required
@require_POST
def verifier_qr(request):
    numero = request.POST.get("token", "").strip()

    try:
        billet = Billet.objects.select_related(
            "reservation",
            "reservation__paiement"
        ).get(numero=numero)

    except (Billet.DoesNotExist, ValueError):
        return JsonResponse({
            "ok": False,
            "message": "Billet introuvable."
        }, status=404)

    with transaction.atomic():
        billet = (
            Billet.objects
            .select_for_update()
            .select_related(
                "reservation",
                "reservation__paiement"
            )
            .get(pk=billet.pk)
        )

        reservation = billet.reservation

        if reservation.statut != "confirmee":
            return JsonResponse({
                "ok": False,
                "message": "Réservation non confirmée ou annulée."
            }, status=400)

        if not billet.valide:
            return JsonResponse({
                "ok": False,
                "message": "Ce billet n'est pas valide."
            }, status=403)

        if reservation.paiement.statut != "confirme":
            return JsonResponse({
                "ok": False,
                "message": "Paiement non confirmé : entrée refusée."
            }, status=403)

        if billet.utilise:
            return JsonResponse({
                "ok": False,
                "message": "Ce billet a déjà été utilisé."
            }, status=409)

        billet.utilise = True
        billet.date_validation = timezone.now()

        billet.save(
            update_fields=["utilise", "date_validation"]
        )

    return JsonResponse({
        "ok": True,
        "message": "Entrée autorisée.",
        "nom": reservation.nom_complet,
        "numero": str(billet.numero),
    })