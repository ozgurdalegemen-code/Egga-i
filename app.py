import os
from flask import Flask, request, jsonify, send_file
from google import genai

app = Flask(__name__)
client = genai.Client()  # anahtarı GEMINI_API_KEY ortam değişkeninden okur
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
KIMLIK = "Senin adın egg.ai. Kullanıcının yapay zeka asistanısın. Samimi ve kısa cevap ver."

@app.get("/")
def ana_sayfa():
    return send_file("index.html")

@app.post("/sohbet")
def sohbet():
    veri = request.get_json(silent=True) or {}
    mesaj = str(veri.get("mesaj", "")).strip()
    if not mesaj:
        return jsonify(hata="Mesaj boş."), 400
    try:
        cevap = client.interactions.create(
            model=MODEL,
            input=mesaj,
            system_instruction=KIMLIK,
            previous_interaction_id=veri.get("onceki"),
        )
        return jsonify(cevap=cevap.output_text, id=cevap.id)
    except Exception as e:
        app.logger.exception(e)
        return jsonify(hata="Cevap alınamadı. Render'da Logs kısmına bak."), 500

if __name__ == "__main__":
    app.run(debug=False)
