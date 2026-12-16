from django.contrib.admin import AdminSite
from django.shortcuts import redirect


class HoliColorAdminSite(AdminSite):
    site_header = "HOLI COLOR — ADMINISTRATION"
    site_title = "HOLI COLOR ADMIN"
    index_title = "Gestion de l'événement"

    # Utiliser notre propre formulaire de connexion
    login_template = "billetterie/admin_login.html"

    def index(self, request, extra_context=None):
        return redirect("billetterie:dashboard")


holi_admin_site = HoliColorAdminSite(name="admin")