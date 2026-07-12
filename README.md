# Qwen3-TTS 한국어 내레이션 파이프라인

오픈웨이트 TTS **Qwen3-TTS 1.7B**(Apache 2.0)를 로컬 GPU에서 상주 서버로 띄우고, 컷별 대본에 **감정 태그(instruct)**를 입혀 세미나·영상 내레이션을 무제한 생성하는 파이프라인입니다.

- 모델: `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` (VRAM 약 4.5GB — 8GB급 GPU면 충분)
- 한국어 화자: `sohee` (내장 화자 9명)
- 핵심 기능: 자연어 말투 지시 — `"퀴즈를 내며 살짝 약올리는 말투로, 템포를 빠르게"` 같은 지시가 그대로 먹힘

구축 과정과 배경은 블로그 글 참고:
[ElevenLabs 구독 끊고 내 GPU로 — 무료 로컬 TTS 트렌드와 Qwen3-TTS 실전 구축기](https://junstellar.github.io/p/qwen3-tts-local-korean-narration/)

## 생성 샘플

`samples/` 폴더에 스타일별 결과물 3개가 들어 있습니다 (블로그에서 바로 재생 가능):

| 파일 | 스타일 |
|---|---|
| `sample1_news.wav` | 뉴스(일기예보) 톤 |
| `sample2_narration.wav` | 차분한 다큐 내레이션 톤 |
| `sample3_emotion.wav` | 놀람/감탄 감정 표현 |

## 설치

```powershell
python -m venv venv
venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cu128
venv\Scripts\python.exe -m pip install -r requirements.txt
```

모델은 첫 실행 시 자동 다운로드됩니다. `flash-attn` 없이도 동작하지만 생성 속도가 오디오 길이의 약 2배쯤 걸립니다(1분 음성에 2분).

## 파일 구성

| 파일 | 역할 |
|---|---|
| `test_korean.py` | 설치 확인용 — 한국어 샘플 3개 생성 |
| `tts_server.py` | **상주 서버** — 모델을 한 번만 로드하고 HTTP로 생성 요청을 받음 (포트 8765) |
| `gen_all_cuts.py` | 컷별 대본 전체 생성 → 60초 단위 파트 병합 |
| `gen_ch1_sohee.py` | 단일 스크립트 생성 예시 (서버 없이 직접 호출) |
| `audio_server.py` | 결과물 WAV를 폰 등에서 스트리밍으로 듣는 간이 웹페이지 (포트 8766) |

## 사용법

### 1. 상주 서버 띄우기

모델 로딩(~1분)을 한 번만 치르고 계속 요청을 받습니다.

```powershell
venv\Scripts\python.exe tts_server.py
```

```
POST http://127.0.0.1:8765/tts
{
  "texts": ["여러분, 오늘 다룰 주제는 피지컬 AI입니다."],
  "speaker": "sohee",
  "instruct": "자신감 있는 일타강사 말투로, 약간 도발적으로",
  "filename": "01_opener.wav"
}
```

결과는 `output/` 에 저장됩니다.

### 2. 컷별 감정 태그 파이프라인

`컷별대본/` 폴더에 컷별 텍스트 파일과 감정 태그 JSON(`컷별_감정태그.json`)을 두고 실행:

```json
[
  {
    "file": "05_quiz2.txt",
    "emotion": "장난스러운 도발",
    "instruct": "퀴즈를 내며 살짝 약올리는 말투로, 템포를 빠르게"
  }
]
```

```powershell
venv\Scripts\python.exe gen_all_cuts.py
```

컷별 WAV는 `output/cuts/`, 60초 단위 병합본은 `output/parts/`(구성은 `parts_manifest.json`)에 저장됩니다. 특정 컷만 마음에 안 들면 그 컷만 재생성 후 파트를 다시 병합하면 됩니다 — 로컬이라 리테이크가 무제한 공짜.

## 라이선스

코드는 자유롭게 쓰세요. 모델(Qwen3-TTS)은 Apache 2.0으로 상업 사용이 가능합니다.
