# 세미나 1회차 챕터 1 — 일타 강사 스타일 내레이션 (sohee)
import numpy as np
import torch
import soundfile as sf
from qwen_tts import Qwen3TTSModel

model = Qwen3TTSModel.from_pretrained(
    "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice",
    device_map="cuda:0",
    dtype=torch.bfloat16,
)

chunks = [
    "자, 첫 번째 챕터 들어갑니다. 왜 피지컬 AI를 하는가. "
    "먼저, 인정할 건 인정하고 시작할게요. 정해진 위치에서, 정해진 물체를, 정해진 순서로 처리한다? "
    "그러면 기존 자동화가 훨씬 쌉니다. 빠르고, 안정적이에요. 이건 피지컬 AI가 못 이깁니다. "
    "게다가 피지컬 AI, 아직 만능 아닙니다. 싸지도 않아요. 로봇 하드웨어부터 데이터 수집, 학습, 안전 검증까지, 돈이 어마어마하게 들어갑니다.",

    "그런데 말이죠, 기존 자동화의 약점이 딱 하나 있어요. 환경이 바뀌면? 물체가 바뀌면? 순서가 바뀌면? "
    "그때마다 사람이 규칙이랑 설비를 전부 다시 설계해야 됩니다. 변화가 너무 많으면 자동화 비용이 안 맞아요. 그래서 결국 누가 하냐? 사람이 합니다. "
    "바로 여기예요. 피지컬 AI가 겨냥하는 곳. 변하는 현실의, 몸 쓰는 일. "
    "모든 자동화를 대체하겠다는 게 아니라, 기존 자동화로는 경제적으로 못 풀었던 영역까지, 학습과 일반화로 들어가겠다는 겁니다. "
    "핵심 멘트, 별표 치세요. 피지컬 AI의 미래는, 자동화의 대체가 아니라, 자동화 가능한 영역의 확장이다.",

    "그럼 어디에 쓰이느냐. 업종 이름부터 외우지 마시고, 기준 네 개부터 보세요. "
    "하나, 사람이 하기엔 위험하거나 힘들다. 둘, 물체와 위치와 환경이 계속 달라서, 고정 규칙으로 못 만든다. "
    "셋, 인력 부족이나 인건비 문제가 크다. 넷, 완전 자율화 전에도, 사람 보조만으로 가치가 나온다. "
    "대표 예시, 딱 두 개만 짚을게요. 물류 피킹, 물체가 매번 다르죠. 다품종 조립, 공정이 계속 바뀝니다. "
    "마지막으로 한 줄 정리. 반복 작업은 많은데, 환경이 매번 달라서 전용 자동화로는 수지가 안 맞았던 곳. 바로 그곳이, 피지컬 AI의 시장입니다.",
]

instruct = "열정적이고 자신감 넘치는 일타 강사가 핵심을 짚어주며 강의하는 말투로"

pieces = []
sr = None
for i, text in enumerate(chunks):
    wavs, sr = model.generate_custom_voice(
        text=text, language="Korean", speaker="sohee", instruct=instruct,
    )
    pieces.append(wavs[0])
    pieces.append(np.zeros(int(sr * 0.4), dtype=wavs[0].dtype))  # 문단 사이 0.4초 쉼
    print(f"chunk {i+1}/{len(chunks)} done")

audio = np.concatenate(pieces)
sf.write("ch1_sohee.wav", audio, sr)
print("saved: ch1_sohee.wav,", round(len(audio) / sr, 1), "sec")
