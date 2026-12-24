import os
import base64
from datetime import date
from flask import Flask, request, jsonify, send_file
from google import genai
from google.genai import types

app = Flask(__name__)
client = genai.Client(http_options=types.HttpOptions(timeout=90000))  # anahtarı GEMINI_API_KEY ortam değişkeninden okur
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
KIMLIK = "Senin adın egg.ai. Kullanıcının yapay zeka asistanısın. Samimi ol. Her zaman en fazla 2-3 cümleyle cevap ver. Düz yazı kullan, Markdown işareti kullanma."
KIMLIK += (
    " Kullanıcı görsel, resim, çizim, animasyon ya da video isterse 2-3 cümle kuralını uygulama: "
    "tek bir eksiksiz SVG kodu yaz. xmlns ve viewBox kullan. Video ya da animasyon istenirse "
    "SVG içinde CSS veya SMIL ile sürekli dönen bir hareket ekle. Script ve dış bağlantı kullanma."
)

@app.get("/")
def ana_sayfa():
    return send_file("index.html")

@app.post("/sohbet")
def sohbet():
    veri = request.get_json(silent=True) or {}
    mesaj = str(veri.get("mesaj", "")).strip()
    foto = veri.get("foto")
    if not mesaj and not foto:
        return jsonify(hata="Mesaj boş."), 400
    gecmis = veri.get("gecmis", [])[-20:]
    icerik = [{"role": g["rol"], "parts": [{"text": g["yazi"]}]} for g in gecmis]
    parcalar = [{"text": mesaj or "Bu fotoğrafta ne var?"}]
    if foto:
        parcalar.append(types.Part.from_bytes(data=base64.b64decode(foto), mime_type="image/jpeg"))
    icerik.append({"role": "user", "parts": parcalar})
    print("Mesaj geldi, Gemini'ye soruluyor", flush=True)
    try:
        talimat = KIMLIK + f" Bugünün tarihi {date.today()}. Haber, meme ya da güncel bir şey sorulursa Google'da ara."
        def sor(araclar):
            return client.models.generate_content(
                model=MODEL,
                contents=icerik,
                config=types.GenerateContentConfig(system_instruction=talimat, tools=araclar),
            )
        not_ = ""
        try:
            cevap = sor([types.Tool(google_search=types.GoogleSearch())])
        except Exception as e:
            app.logger.warning("Arama çalışmadı: %s", e)
            cevap = sor(None)
            not_ = "\n\n(Güncel arama şu an çalışmadı, bilgi eski olabilir.)"
        print("Gemini cevap verdi", flush=True)
        return jsonify(cevap=(cevap.text or "Boş cevap geldi.") + not_)
    except Exception as e:
        app.logger.exception(e)
        return jsonify(hata=f"Hata: {type(e).__name__}: {str(e)[:300]}"), 500

if __name__ == "__main__":
    app.run(debug=False)
