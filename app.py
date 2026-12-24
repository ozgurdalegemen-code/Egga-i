import os
from flask import Flask, request, jsonify, send_file
from google import genai
from google.genai import types

app = Flask(__name__)
client = genai.Client(http_options=types.HttpOptions(timeout=90000))  # anahtarı GEMINI_API_KEY ortam değişkeninden okur
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
KIMLIK = "Senin adın egg.ai. Kullanıcının yapay zeka asistanısın. Samimi ol. Ayrıntılı ve uzun cevap ver, örneklerle açıkla. Düz yazı kullan, Markdown işareti kullanma."

@app.get("/")
def ana_sayfa():
    return send_file("index.html")

@app.post("/sohbet")
def sohbet():
    veri = request.get_json(silent=True) or {}
    mesaj = str(veri.get("mesaj", "")).strip()
    if not mesaj:
        return jsonify(hata="Mesaj boş."), 400
    gecmis = veri.get("gecmis", [])[-20:]
    icerik = [{"role": g["rol"], "parts": [{"text": g["yazi"]}]} for g in gecmis]
    icerik.append({"role": "user", "parts": [{"text": mesaj}]})
    print("Mesaj geldi, Gemini'ye soruluyor", flush=True)
    try:
        cevap = client.models.generate_content(
            model=MODEL,
            contents=icerik,
            config=types.GenerateContentConfig(system_instruction=KIMLIK),
        )
        print("Gemini cevap verdi", flush=True)
        return jsonify(cevap=cevap.text or "Boş cevap geldi.")
    except Exception as e:
        app.logger.exception(e)
        return jsonify(hata=f"Hata: {type(e).__name__}: {str(e)[:300]}"), 500

if __name__ == "__main__":
    app.run(debug=False)
