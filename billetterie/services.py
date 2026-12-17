import base64
from io import BytesIO

import qrcode


def generer_qr_code_data_uri(ticket):
    """
    Génère le QR code directement en mémoire.
    Le QR contient le numéro unique du billet.
    Aucun fichier média n'est nécessaire.
    """
    qr = qrcode.QRCode(
        version=1,
        box_size=8,
        border=3
    )

    qr.add_data(str(ticket.numero))
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="#202020",
        back_color="white"
    )

    buffer = BytesIO()
    image.save(buffer, format="PNG")

    encoded = base64.b64encode(
        buffer.getvalue()
    ).decode("ascii")

    return f"data:image/png;base64,{encoded}"