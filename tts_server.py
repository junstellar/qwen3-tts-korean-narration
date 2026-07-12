# Qwen3-TTS 상주 서버 — 모델을 한 번만 로드하고 HTTP로 생성 요청을 받는다.
# 실행: venv\Scripts\python.exe tts_server.py  (포트 8765)
# 요청: POST /tts  {"texts": ["문단1", "문단2"], "speaker": "sohee", "instruct": "...", "filename": "out.wav"}
import os

import numpy as np
import torch
import soundfile as sf
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from qwen_tts import Qwen3TTSModel

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")

print("모델 로딩 중...")
model = Qwen3TTSModel.from_pretrained(
    "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice",
    device_map="cuda:0",
    dtype=torch.bfloat16,
)
print("모델 로딩 완료.")

app = FastAPI()


class TTSRequest(BaseModel):
    texts: list[str]
    speaker: str = "sohee"
    language: str = "Korean"
    instruct: str | None = None
    filename: str = "output.wav"
    gap_sec: float = 0.4


@app.get("/health")
def health():
    return {"status": "ok", "speakers": model.get_supported_speakers()}


@app.post("/tts")
def tts(req: TTSRequest):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    pieces = []
    sr = None
    for text in req.texts:
        kwargs = dict(text=text, language=req.language, speaker=req.speaker)
        if req.instruct:
            kwargs["instruct"] = req.instruct
        wavs, sr = model.generate_custom_voice(**kwargs)
        pieces.append(wavs[0])
        pieces.append(np.zeros(int(sr * req.gap_sec), dtype=wavs[0].dtype))
    audio = np.concatenate(pieces)
    path = f"{OUTPUT_DIR}/{req.filename}"
    sf.write(path, audio, sr)
    return {"path": path, "duration_sec": round(len(audio) / sr, 1)}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8765)
