# Qwen3-TTS 한국어 테스트 — CustomVoice 1.7B
import torch
import soundfile as sf
from qwen_tts import Qwen3TTSModel

model = Qwen3TTSModel.from_pretrained(
    "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice",
    device_map="cuda:0",
    dtype=torch.bfloat16,
)

print("지원 언어:", model.get_supported_languages())
print("지원 화자:", model.get_supported_speakers())

samples = [
    ("sample1_news.wav",
     "오늘 서울의 낮 최고 기온은 33도까지 오르겠고, 내륙 곳곳에 소나기가 지나겠습니다.",
     None),
    ("sample2_narration.wav",
     "인공지능 기술은 지난 십 년간 놀라운 속도로 발전해 왔습니다. 이제 우리는 컴퓨터와 자연스럽게 대화하는 시대에 살고 있죠.",
     None),
    ("sample3_emotion.wav",
     "정말요? 그게 진짜 된다고요? 와, 이건 생각보다 훨씬 대단한데요!",
     "신나고 놀란 말투로"),
]

speakers = model.get_supported_speakers()
speaker = "sohee" if "sohee" in speakers else speakers[0]
print("사용 화자:", speaker)
for fname, text, instruct in samples:
    kwargs = dict(text=text, language="Korean", speaker=speaker)
    if instruct:
        kwargs["instruct"] = instruct
    wavs, sr = model.generate_custom_voice(**kwargs)
    sf.write(fname, wavs[0], sr)
    print(f"생성 완료: {fname}")

print("끝. VRAM 사용량:", round(torch.cuda.max_memory_allocated() / 1e9, 2), "GB")
