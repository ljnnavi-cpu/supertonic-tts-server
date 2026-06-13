import json
from fastapi import FastAPI, WebSocket

app = FastAPI()

# Tải model TTS một lần khi server khởi động.
# Lần đầu chạy sẽ mất thời gian để tải model từ Hugging Face.
from supertonic import TTS
tts = TTS(auto_download=True)


@app.get("/")
def health():
    """Trang kiểm tra: mở link này trên trình duyệt sẽ thấy chữ ok
    nếu server đang hoạt động."""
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

            style = tts.get_voice_style(voice_name=voice)
            wav, _ = tts.synthesize(text, voice_style=style, lang=lang, speed=speed)

            await ws.send_bytes(wav)
    except Exception as e:
        print("Connection closed:", e)
