from io import BytesIO

import qrcode
from django.core.files.base import ContentFile


def generer_qr_code(ticket):
    # Le QR contient uniquement l'identifiant unique du billet.
    qr = qrcode.QRCode(version=1, box_size=8, border=3)
    qr.add_data(str(ticket.numero))
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="#202020",
        back_color="white"
    )

    buffer = BytesIO()
    image.save(buffer, format="PNG")

    ticket.qr_code.save(
        f"ticket-{ticket.numero}.png",
        ContentFile(buffer.getvalue()),
        save=True
    )