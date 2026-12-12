"""Génère l'affiche et le QR du jour (date de Genève).

Lancé chaque matin par .github/workflows/affiche-du-jour.yml.
Sorties : vip/affiche-du-jour.png et vip/qr-du-jour.png
"""
import datetime, json, os, zoneinfo
import qrcode
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
VIP = os.path.dirname(HERE)
SITE = "https://maxlile812-debug.github.io/Il-rang/vip/"
HEURE = "19H00"

JOURS = ["LUNDI", "MARDI", "MERCREDI", "JEUDI", "VENDREDI", "SAMEDI", "DIMANCHE"]
MOIS = ["JANVIER", "FÉVRIER", "MARS", "AVRIL", "MAI", "JUIN", "JUILLET",
        "AOÛT", "SEPTEMBRE", "OCTOBRE", "NOVEMBRE", "DÉCEMBRE"]


def font(name, size):
    return ImageFont.truetype(os.path.join(HERE, "fonts", name), size)


def main():
    today = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Zurich")).date()
    url = SITE + "?d=" + today.strftime("%Y%m%d")  # le code change chaque jour

    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=20, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    q = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    q.save(os.path.join(VIP, "qr-du-jour.png"))

    # Guest spécial : activé ou non dans vip/config.json ("guest": true / false)
    try:
        with open(os.path.join(VIP, "config.json"), encoding="utf-8") as fh:
            guest = json.load(fh).get("guest") is True
    except (OSError, ValueError):
        guest = False
    base = "base-guest.png" if guest else "base.png"
    bg = Image.open(os.path.join(HERE, base)).convert("RGB")
    W = bg.width
    d = ImageDraw.Draw(bg, "RGBA")
    gold = (255, 205, 80)

    # Carte date
    d.rounded_rectangle([(60, 1575), (640, 1835)], radius=24, fill=(25, 0, 5, 190), outline=(245, 190, 60, 255), width=3)
    jour = JOURS[today.weekday()]
    date_txt = f"{today.day} {MOIS[today.month - 1]}"
    d.text((90, 1600), jour, font=font("Inter-ExtraBold.otf", 40), fill="white")
    size = 62
    while d.textlength(date_txt, font=font("InterDisplay-Black.otf", size)) > 520:
        size -= 2
    d.text((90, 1648), date_txt, font=font("InterDisplay-Black.otf", size), fill=gold)
    d.text((90, 1735), f"{HEURE} • EN LIGNE SUR ZOOM", font=font("Inter-Bold.otf", 33), fill="white")

    # QR
    d.rounded_rectangle([(680, 1575), (1020, 1835)], radius=22, fill="white", outline=(245, 190, 60, 255), width=4)
    bg.paste(q.resize((240, 240), Image.NEAREST), (720, 1585))

    t = "SCANNE POUR RÉSERVER TON TICKET VIP"
    f = font("Inter-Black.otf", 32)
    d.text(((W - d.textlength(t, font=f)) / 2, 1860), t, font=f, fill=gold)

    bg.save(os.path.join(VIP, "affiche-du-jour.png"))
    print(today.isoformat(), url)


if __name__ == "__main__":
    main()
