
import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from openai import OpenAI

app = FastAPI(title="ALRAAED AI")

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

class OfferRequest(BaseModel):
    details: str

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html lang="de">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>ALRAAED AI</title>
        <style>
            body {
                background: #111;
                color: white;
                font-family: Arial;
                padding: 25px;
            }
            h1 { color: #d4af37; }
            textarea {
                width: 100%;
                height: 180px;
                padding: 12px;
                box-sizing: border-box;
                font-size: 16px;
            }
            button {
                background: #d4af37;
                padding: 14px;
                width: 100%;
                border: 0;
                margin-top: 15px;
                font-size: 17px;
                font-weight: bold;
            }
            pre {
                white-space: pre-wrap;
                background: #222;
                padding: 15px;
            }
        </style>
    </head>
    <body>
        <h1>ALRAAED AI</h1>
        <h3>Angebote automatisch erstellen</h3>
        <textarea id="details"
        placeholder="Beschreiben Sie den Auftrag und die Arbeiten..."></textarea>
        <button onclick="generateOffer()">Angebot erstellen</button>
        <h3>Ihr Angebot:</h3>
        <pre id="result">Hier erscheint Ihr Angebot.</pre>

        <script>
        async function generateOffer() {
            const details = document.getElementById("details").value;
            const result = document.getElementById("result");

            if (!details.trim()) {
                result.textContent = "Bitte Auftrag beschreiben.";
                return;
            }

            result.textContent = "Angebot wird erstellt...";

            try {
                const response = await fetch("/generate-offer", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({details: details})
                });

                const data = await response.json();
if (data.detail) throw new Error(data.detail);
                if (!response.ok) {
                    throw new Error(data.detail || "Fehler");
                }

                result.textContent = data.offer;
            } catch (error) {
                result.textContent = "Fehler: " + error.message;
            }
        }
        </script>
    </body>
    </html>
    """

@app.post("/generate-offer")
def generate_offer(request: OfferRequest):
    try:
        response = client.responses.create(
            model="gpt-6.3-astra",
            instructions="""
            Du bist der professionelle Angebotsassistent
            der Firma ALRAAED Renovierungen.

            Erstelle professionelle deutsche Angebote
            für Renovierungs- und Bauarbeiten.

            Berücksichtige:
            - Fliesenarbeiten
            - Malerarbeiten
            - Trockenbau
            - Renovierungen
            - Fassadenarbeiten

            Schreibe klar, professionell und geschäftlich.
            Erfinde niemals Preise, Mengen oder Kundendaten.
            Wenn Angaben fehlen, markiere sie als offen.
            Unterscheide Netto, 19% MwSt. und Brutto.
            Gib das Angebot übersichtlich aus.
            """,
            input=request.details
        )

        return {"offer": response.output_text}

    except Exception as error:
        return {"detail": str(error)}

@app.get("/health")
def health():
    return {"status": "ALRAAED AI is running"}
