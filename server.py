import os
import json

# Giới hạn số luồng ONNX Runtime sử dụng để giảm tải bộ nhớ
# (phải set TRƯỚC khi import supertonic / onnxruntime)
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["ORT_NUM_THREADS"] = "1"

from fastapi import FastAPI, WebSocket

app = FastAPI()

tts = None  # model sẽ được tải lười (lazy) khi có request đầu tiên


def get_tts():
    global tts
    if tts is None:
        from supertonic import TTS
        tts = TTS(auto_download=True)
    return tts


@app.get("/")
def health():
    """Trang kiểm tra: mở link này sẽ thấy {"status":"ok"}."""
    return {"status": "ok"}


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            data = await ws.receive_text()
            req = json.loads(data)

            text = req.get("text", "")
            lang = req.get("lang", "ko")
            voice = req.get("voice", "F1")
            speed = req.get("speed", 0.75)

            if not text:
                continue

            engine = get_tts()
            style = engine.get_voice_style(voice_name=voice)
            wav, _ = engine.synthesize(text, voice_style=style, lang=lang, speed=speed)

            await ws.send_bytes(wav)
    except Exception as e:
        print("Connection closed:", e)
