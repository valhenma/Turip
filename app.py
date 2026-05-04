from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"

@app.route("/jarvis", methods=["POST"])
def jarvis():
    data = request.json
    mensaje = data.get("mensaje")

    respuesta = requests.post(
        OLLAMA_URL,
        json={
            "model": "llama3",
            "prompt": mensaje,
            "stream": False
        }
    )

    return jsonify(respuesta.json())

app.run(host="0.0.0.0", port=5000)