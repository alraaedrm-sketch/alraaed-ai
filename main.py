
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from html import escape
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import      getSampleStyleSheet.              from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Table, TableStyle
app = FastAPI(title="ALRAAED Renovierungen")
@app.get("/logo")
def logo():
    return FileResponse("alraaed-logo.jpg", media_type="image/jpeg")
STYLE ="""


<style>
*{box-sizing:border-box}
body{margin:0;background:#f3f5f6;color:#333;
font-family:Arial,sans-serif}
header{background:#fff;padding:22px;
border-bottom:5px solid #f28c28}
.logo{font-size:27px;font-weight:bold;color:#555}
.logo span{color:#f28c28}
.sub{color:#159eaa;margin-top:6px}
main{max-width:760px;margin:25px auto;padding:20px}
.card{background:white;padding:25px;border-radius:12px;
box-shadow:0 3px 15px #0001}
h2{color:#159eaa}
label{display:block;margin-top:15px;font-weight:bold}
input,textarea,select{width:100%;padding:13px;
margin-top:7px;border:1px solid #ccc;border-radius:6px;
font-size:16px}
button{background:#f28c28;color:white;border:0;
padding:15px 25px;border-radius:7px;
font-size:16px;font-weight:bold;margin-top:22px;
width:100%;cursor:pointer}
button:hover{background:#dc7615}
.result{border-top:4px solid #159eaa;margin-top:25px;
padding-top:15px}
.total{font-size:23px;font-weight:bold;color:#159eaa}
footer{text-align:center;color:#777;margin:25px}
@media print{
body{background:white}
button,.form{display:none}
.card{box-shadow:none}
}
</style>
"""

def page(content):
    return HTMLResponse("""
    <!DOCTYPE html>
    <html lang="de">
    <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>ALRAAED Renovierungen</title>
    """ + STYLE + """
    </head>
    <img src="/logo" alt="ALRAAED" style="max-width:260px;height:auto;">
      <div class="sub">RENOVIERUNGEN · HANDWERK · SANIERUNG</div>
    </header>
    <main>
    """ + content + """
    </main>
    <footer>© ALRAAED Renovierungen</footer>
    </body></html>
    """)

@app.get("/", response_class=HTMLResponse)
def start():
    return page("""
    <div class="card">
    <h2>Angebot erstellen</h2>
    <p>Erstellen Sie ein professionelles Angebot für Ihre Kunden.</p>
    <form class="form" action="/angebot" method="get">

    <label>Kundenname</label>
    <input name="customer" required placeholder="Name des Kunden">

    <label>Kundenadresse</label>
    <input name="address" placeholder="Straße, PLZ, Ort">

    <label>Arbeitsleistung</label>
    <textarea name="service" required rows="4"
    placeholder="z.B. Fliesenarbeiten, Malerarbeiten, Trockenbau"></textarea>

    <label>Menge</label>
    <input name="quantity" type="number" step="0.01"
    min="0.01" value="1" required>

    <label>Einheit</label>
    <select name="unit">
    <option value="m²">m²</option>
    <option value="Stück">Stück</option>
    <option value="Stunden">Stunden</option>
    <option value="Pauschal">Pauschal</option>
    </select>

    <label>Preis pro Einheit (Netto €)</label>
    <input name="unit_price" type="number" step="0.01"
    min="0" required placeholder="z.B. 45">

    <label>Zusätzliche Informationen</label>
    <textarea name="notes" rows="3"
    placeholder="Material, Termine, Zahlungsbedingungen..."></textarea>

    <button type="submit">Angebot erstellen</button>
    </form>
    </div>
    """)

@app.get("/angebot", response_class=HTMLResponse)
def angebot(
    customer: str,
    address: str = "",
    service: str = "",
    quantity: float = 1,
    unit: str = "m²",
    unit_price: float = 0,
    notes: str = ""
):
    if quantity <= 0 or unit_price < 0:
        return page('<div class="card">Ungültige Preisangaben. <a href="/">Zurück</a></div>')

    net = quantity * unit_price
    vat = net * 0.19
    gross = net + vat

    money = lambda x: f"{x:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")

    customer = escape(customer)
    address = escape(address)
    service = escape(service).replace("\n", "<br>")
    notes = escape(notes).replace("\n", "<br>")

    return page(f"""
    <div class="card">
    <h2>Angebot – ALRAAED Renovierungen</h2>
    <p><b>Kunde:</b> {customer}</p>
    <p><b>Adresse:</b> {address}</p>
    <p><b>Datum:</b> {__import__('datetime').date.today().strftime('%d.%m.%Y')}</p>

    <div class="result">
    <h3>Leistungsbeschreibung</h3>
    <p>{service}</p>

    <p>Menge: {quantity:g} {escape(unit)}</p>
    <p>Einzelpreis Netto: {money(unit_price)}</p>
    <hr>
    <p>Nettobetrag: <b>{money(net)}</b></p>
    <p>Mehrwertsteuer 19%: {money(vat)}</p>
    <p class="total">Gesamtbetrag Brutto: {money(gross)}</p>
    </div>

    <p><b>Zusätzliche Informationen:</b><br>{notes}</p>
    <p>Wir bedanken uns für Ihre Anfrage und freuen uns auf die Zusammenarbeit.</p>

    <button onclick="window.print()">Angebot drucken / als PDF speichern</button>
    <p><a href="/">Neues Angebot erstellen</a></p>
    </div>
    """)
     @app.get("/health")
     def health():
            return {"status": "ok", "app": "ALRAAED Renovierungen"}             
    @app.get("/angebot.pdf")
    def angebot_pdf(
    customer: str,
    address: str = "",
    service: str = "",
    quantity: float = 1,
    unit: str = "m²",
    unit_price: float = 0,
    notes: str = ""
):
    from fastapi.responses import Response

    net = quantity * unit_price
    vat = net * 0.19
    gross = net + vat

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()

    content = [
        Paragraph("ALRAAED RENOVIERUNGEN", styles["Title"]),
        Paragraph("ANGEBOT", styles["Heading2"]),
        Paragraph("Kunde: " + escape(customer), styles["Normal"]),
        Paragraph("Adresse: " + escape(address), styles["Normal"]),
        Spacer(1, 20),
        Paragraph("Leistungsbeschreibung", styles["Heading2"]),
        Paragraph(escape(service), styles["Normal"]),
        Spacer(1, 15),
        Paragraph(f"Menge: {quantity} {escape(unit)}", styles["Normal"]),
        Paragraph(f"Einzelpreis Netto: {net:.2f} EUR", styles["Normal"]),
        Paragraph(f"Nettobetrag: {net:.2f} EUR", styles["Normal"]),
        Paragraph(f"Mehrwertsteuer 19%: {vat:.2f} EUR", styles["Normal"]),
        Paragraph(f"Gesamtbetrag Brutto: {gross:.2f} EUR", styles["Heading2"]),
        Paragraph("Zusätzliche Informationen: " + escape(notes), styles["Normal"])
    ]

    doc.build(content)
    return Response(
        content=buffer.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=ALRAAED-Angebot.pdf"}
    )
    
