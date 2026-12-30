
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from decimal import Decimal, InvalidOperation
from datetime import date

app = FastAPI(title="ALRAAED AI")


class OfferRequest(BaseModel):
    details: str
    netto: str = ""


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html lang="de">
    <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>ALRAAED Renovierungen</title>
    <style>
    body {background:#111;color:white;font-family:Arial;padding:20px}
    h1 {color:#d4af37}
    textarea,input {width:100%;padding:12px;box-sizing:border-box;margin:8px 0}
    textarea {height:160px}
    button {background:#d4af37;padding:15px;width:100%;
    border:0;font-size:17px;font-weight:bold;margin-top:12px}
    pre {white-space:pre-wrap;background:#222;padding:15px}
    </style>
    </head>
    <body>
    <h1>ALRAAED Renovierungen</h1>
    <h3>Angebot erstellen</h3>
    <p>Beschreibung der Arbeiten:</p>
    <textarea id="details" placeholder="Beschreiben Sie die Arbeiten..."></textarea>
    <p>Nettopreis in Euro (optional):</p>
    <input id="netto" type="number" step="0.01" placeholder="z.B. 2500">
    <button onclick="generateOffer()">Angebot erstellen</button>
    <h3>Ihr Angebot:</h3>
    <pre id="result">Hier erscheint Ihr Angebot.</pre>
    <button onclick="copyOffer()">Angebot kopieren</button>

    <script>
    async function generateOffer() {
      const details = document.getElementById("details").value;
      const netto = document.getElementById("netto").value;
      const result = document.getElementById("result");

      if (!details.trim()) {
        result.textContent = "Bitte Arbeiten beschreiben.";
        return;
      }

      result.textContent = "Angebot wird erstellt...";

      try {
        const response = await fetch("/generate-offer", {
          method: "POST",
          headers: {"Content-Type":"application/json"},
          body: JSON.stringify({details, netto})
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Fehler");
        result.textContent = data.offer;
      } catch(error) {
        result.textContent = "Fehler: " + error.message;
      }
    }

    function copyOffer() {
      navigator.clipboard.writeText(
        document.getElementById("result").textContent
      ).then(() => alert("Angebot kopiert!"));
    }
    </script>
    </body>
    </html>
    """


@app.post("/generate-offer")
def generate_offer(request: OfferRequest):
    try:
        if not request.details.strip():
            return {"detail": "Bitte Arbeiten beschreiben."}

        offer = f"""ALRAAED RENOVIERUNGEN
ANGEBOT

Datum: {date.today().strftime('%d.%m.%Y')}

Sehr geehrte Damen und Herren,

vielen Dank für Ihre Anfrage.

Wir unterbreiten Ihnen folgendes Angebot:

LEISTUNGSBESCHREIBUNG:
{request.details}

PREISÜBERSICHT:
"""

        if request.netto.strip():
            netto = Decimal(request.netto)
            if netto < 0:
                return {"detail": "Der Preis darf nicht negativ sein."}
            mwst = netto * Decimal("0.19")
            brutto = netto + mwst

            offer += f"""
Netto:       {netto:.2f} EUR
19% MwSt.:   {mwst:.2f} EUR
Gesamt:      {brutto:.2f} EUR
"""
        else:
            offer += """
Nettobetrag: [Bitte ergänzen]
19% MwSt.:   [Bitte ergänzen]
Gesamt:      [Bitte ergänzen]
"""

        offer += """
Wir freuen uns auf Ihren Auftrag.

Mit freundlichen Grüßen

ALRAAED RENOVIERUNGEN
"""

        return {"offer": offer}

    except InvalidOperation:
        return {"detail": "Bitte einen gültigen Preis eingeben."}
    except Exception as error:
        return {"detail": str(error)}


@app.get("/health")
def health():
    return {"status": "ALRAAED AI is running"}
