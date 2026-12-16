#!/usr/bin/env python3
"""Generate fictitious German sample documents for the Paperless-ngx demo."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "samples")
os.makedirs(OUT, exist_ok=True)

FIRMA_A = dict(name="Karton Demo Handel GmbH (Unternehmen A)", strasse="Beispielweg 1", ort="12345 Musterstadt",
               steuer="USt-IdNr.: DE000000001", bank="IBAN: DE00 0000 0000 0000 0000 01 (fiktiv)")
FIRMA_B = dict(name="Karton Demo Logistik GmbH (Unternehmen B)", strasse="Musterallee 22", ort="54321 Beispielhausen",
               steuer="USt-IdNr.: DE000000002", bank="IBAN: DE00 0000 0000 0000 0000 02 (fiktiv)")

def eur(x):
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " €"

def draw(fname, kind, sender, recipient, number, date, items, extra_lines=(), delivery=False, kunde_nr=None):
    path = os.path.join(OUT, fname)
    c = canvas.Canvas(path, pagesize=A4)
    W, H = A4
    c.setFont("Helvetica", 7)
    c.setFillGray(0.4)
    c.drawString(20*mm, H-12*mm, "DEMO – alle Angaben sind frei erfunden (Paperless-ngx Testumgebung Deepware)")
    c.setFillGray(0)
    c.setFont("Helvetica", 8)
    c.drawString(20*mm, H-40*mm, f"{sender['name']} · {sender['strasse']} · {sender['ort']}")
    c.setFont("Helvetica-Bold", 11)
    y = H-52*mm
    for line in recipient:
        c.drawString(20*mm, y, line); y -= 5.5*mm
    c.setFont("Helvetica-Bold", 16)
    c.drawString(20*mm, H-90*mm, kind)
    c.setFont("Helvetica", 10)
    meta_y = H-90*mm
    rows = [(f"{kind.split()[0]}snummer:" if kind != "Lieferschein" else "Lieferscheinnummer:", number),
            ("Datum:", date)]
    if kunde_nr:
        rows.append(("Kundennummer:", kunde_nr))
    for k, v in rows:
        c.drawRightString(150*mm, meta_y, k)
        c.drawRightString(190*mm, meta_y, v)
        meta_y -= 5.5*mm
    y = H-110*mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(20*mm, y, "Pos.")
    c.drawString(32*mm, y, "Bezeichnung")
    c.drawRightString(125*mm, y, "Menge")
    if not delivery:
        c.drawRightString(155*mm, y, "Einzelpreis")
        c.drawRightString(190*mm, y, "Gesamt")
    c.line(20*mm, y-2*mm, 190*mm, y-2*mm)
    y -= 8*mm
    c.setFont("Helvetica", 9)
    netto = 0.0
    for i, (desc, qty, unit, price) in enumerate(items, 1):
        c.drawString(20*mm, y, str(i))
        c.drawString(32*mm, y, desc)
        c.drawRightString(125*mm, y, f"{qty} {unit}")
        if not delivery:
            total = qty * price
            netto += total
            c.drawRightString(155*mm, y, eur(price))
            c.drawRightString(190*mm, y, eur(total))
        y -= 6*mm
    if not delivery:
        ust = round(netto * 0.19, 2)
        y -= 4*mm
        c.line(120*mm, y+3*mm, 190*mm, y+3*mm)
        for label, val, bold in [("Nettobetrag", netto, False), ("zzgl. 19 % USt.", ust, False),
                                 ("Gutschriftbetrag" if kind == "Gutschrift" else "Rechnungsbetrag", netto + ust, True)]:
            c.setFont("Helvetica-Bold" if bold else "Helvetica", 10)
            c.drawRightString(155*mm, y, label)
            c.drawRightString(190*mm, y, eur(val))
            y -= 6*mm
    y -= 8*mm
    c.setFont("Helvetica", 9)
    for line in extra_lines:
        c.drawString(20*mm, y, line); y -= 5*mm
    c.setFont("Helvetica", 8)
    c.drawString(20*mm, 20*mm, f"{sender['name']} · {sender['strasse']} · {sender['ort']} · {sender['steuer']}")
    c.drawString(20*mm, 16*mm, sender["bank"])
    c.save()
    print("wrote", fname)

def addr(p):
    return [p["name"], p["strasse"], p["ort"]]

MP = dict(name="Musterpapier GmbH", strasse="Papierstraße 5", ort="11111 Papierdorf", steuer="USt-IdNr.: DE000000101", bank="IBAN: DE00 0000 0000 0000 0001 01 (fiktiv)")
WP = dict(name="Wellpappe Beispiel AG", strasse="Wellenweg 8", ort="22222 Wellenstadt", steuer="USt-IdNr.: DE000000102", bank="IBAN: DE00 0000 0000 0000 0001 02 (fiktiv)")
KS = dict(name="Beispielkunde Shop GmbH", strasse="Ladenstraße 3", ort="33333 Ladenburg", steuer="", bank="")
MH = dict(name="Musterhandel Beispiel e.K.", strasse="Handelsring 14", ort="44444 Handelsheim", steuer="", bank="")
FP = dict(name="Fiktiv-Pack Test GmbH", strasse="Testgasse 9", ort="55555 Testhofen", steuer="", bank="")

# Incoming invoices (Eingangsrechnung): suppliers -> company A / B
draw("A_Eingangsrechnung_Musterpapier_2026-0117.pdf", "Rechnung", MP, addr(FIRMA_A), "MP-2026-0117", "14.01.2026",
     [("Kraftpapierrolle 80 g/m², 100 cm breit", 12, "Rolle", 48.50), ("Packpapier-Zuschnitte 50x75 cm", 30, "Pack", 12.90)],
     ["Zahlbar innerhalb von 14 Tagen ohne Abzug.", "Status: bezahlt am 26.01.2026"], kunde_nr="KD-A-1001")
draw("A_Eingangsrechnung_Wellpappe_WB-44821.pdf", "Rechnung", WP, addr(FIRMA_A), "WB-44821", "03.02.2026",
     [("Wellpapp-Faltkarton 400x300x200 mm, 1-wellig", 1500, "Stk.", 0.42), ("Wellpapp-Faltkarton 600x400x400 mm, 2-wellig", 600, "Stk.", 1.15)],
     ["Zahlbar innerhalb von 30 Tagen.", "Status: offen"], kunde_nr="KD-A-1001")
draw("B_Eingangsrechnung_Wellpappe_WB-45002.pdf", "Rechnung", WP, addr(FIRMA_B), "WB-45002", "11.02.2026",
     [("Paletten-Abdeckkarton 1200x800 mm", 400, "Stk.", 1.85), ("Kantenschutzleisten 1000 mm", 800, "Stk.", 0.36)],
     ["Zahlbar innerhalb von 30 Tagen.", "Status: bezahlt am 05.03.2026"], kunde_nr="KD-B-2001")
draw("B_Eingangsrechnung_FiktivPack_FP-2026-339.pdf", "Rechnung", FP, addr(FIRMA_B), "FP-2026-339", "20.02.2026",
     [("Stretchfolie 500 mm, 23 µm", 60, "Rolle", 7.40), ("Umreifungsband PP 12 mm", 25, "Rolle", 18.20)],
     ["Zahlbar innerhalb von 14 Tagen.", "Status: offen"], kunde_nr="KD-B-2001")

# Outgoing invoices (Ausgangsrechnung): company A / B -> customers
draw("A_Ausgangsrechnung_BeispielkundeShop_RE-A-2026-0042.pdf", "Rechnung", FIRMA_A, addr(KS), "RE-A-2026-0042", "22.01.2026",
     [("Versandkarton DHL-Format 350x250x100 mm, bedruckt", 2000, "Stk.", 0.58), ("Füllmaterial Papier 380 mm", 40, "Rolle", 9.80)],
     ["Zahlbar innerhalb von 14 Tagen ohne Abzug.", "Status: bezahlt"], kunde_nr="K-10042")
draw("A_Ausgangsrechnung_Musterhandel_RE-A-2026-0051.pdf", "Rechnung", FIRMA_A, addr(MH), "RE-A-2026-0051", "09.02.2026",
     [("Faltkarton 300x200x150 mm", 5000, "Stk.", 0.27), ("Klebeband Papier 50 mm", 120, "Rolle", 2.35)],
     ["Zahlbar innerhalb von 14 Tagen ohne Abzug.", "Status: offen"], kunde_nr="K-10077")
draw("B_Ausgangsrechnung_BeispielkundeShop_RE-B-2026-0018.pdf", "Rechnung", FIRMA_B, addr(KS), "RE-B-2026-0018", "17.02.2026",
     [("Lager- und Kommissionierservice Januar 2026", 1, "Pausch.", 1850.00), ("Palettenversand national", 36, "Pal.", 42.00)],
     ["Zahlbar innerhalb von 14 Tagen ohne Abzug.", "Status: bezahlt"], kunde_nr="K-20018")
draw("B_Ausgangsrechnung_Musterhandel_RE-B-2026-0023.pdf", "Rechnung", FIRMA_B, addr(MH), "RE-B-2026-0023", "27.02.2026",
     [("Retourenbearbeitung Februar 2026", 210, "Stk.", 1.90), ("Karton-Recycling Abholung", 4, "Abh.", 65.00)],
     ["Zahlbar innerhalb von 14 Tagen ohne Abzug.", "Status: offen"], kunde_nr="K-20031")

# Credit note (Gutschrift) from company A to a customer
draw("A_Gutschrift_BeispielkundeShop_GS-A-2026-0007.pdf", "Gutschrift", FIRMA_A, addr(KS), "GS-A-2026-0007", "02.03.2026",
     [("Gutschrift für beschädigte Versandkartons zu RE-A-2026-0042", 150, "Stk.", 0.58)],
     ["Der Betrag wird mit der nächsten Rechnung verrechnet.", "Bezug: Rechnung RE-A-2026-0042"], kunde_nr="K-10042")

# Delivery note (Lieferschein) from company B to a customer
draw("B_Lieferschein_Musterhandel_LS-B-2026-0112.pdf", "Lieferschein", FIRMA_B, addr(MH), "LS-B-2026-0112", "25.02.2026",
     [("Faltkarton 300x200x150 mm", 5000, "Stk.", 0), ("Klebeband Papier 50 mm", 120, "Rolle", 0)],
     ["Ware vollständig und unbeschädigt erhalten.", "Unterschrift Empfänger: ______________________"], delivery=True, kunde_nr="K-20031")
