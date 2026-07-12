# Qwen3-TTS Korean Narration Pipeline

Run the open-weight **Qwen3-TTS 1.7B** (Apache 2.0) as a resident server on a local GPU, and generate unlimited seminar/video narration by attaching **emotion tags (natural-language `instruct` prompts)** to per-cut scripts.

- Model: `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` (~4.5 GB VRAM — an 8 GB GPU is plenty)
- Korean speaker: `sohee` (9 built-in speakers)
- Key feature: natural-language style control — an instruct like *"퀴즈를 내며 살짝 약올리는 말투로, 템포를 빠르게"* ("in a playful, teasing quiz-host tone, at a fast tempo") just works

Background and build story (in Korean):
[ElevenLabs 구독 끊고 내 GPU로 — 무료 로컬 TTS 트렌드와 Qwen3-TTS 실전 구축기](https://junstellar.github.io/p/qwen3-tts-local-korean-narration/)

## Generated samples

Three style samples are included in `samples/` (also playable on the blog post):

| File | Style |
|---|---|
| `sample1_news.wav` | News (weather forecast) tone |
| `sample2_narration.wav` | Calm documentary narration tone |
| `sample3_emotion.wav` | Surprised / excited emotional delivery |

## Install

```powershell
python -m venv venv
venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cu128
venv\Scripts\python.exe -m pip install -r requirements.txt
```

The model downloads automatically on first run. Works without `flash-attn`, but generation then takes roughly 2× the audio length (2 minutes for 1 minute of speech).

## Files

| File | Role |
|---|---|
| `test_korean.py` | Install check — generates the three Korean samples |
| `tts_server.py` | **Resident server** — loads the model once, serves generation over HTTP (port 8765) |
| `gen_all_cuts.py` | Generates every cut script, then merges into ~60-second parts |
| `gen_ch1_sohee.py` | Single-script generation example (direct call, no server) |
| `audio_server.py` | Minimal web page to stream output WAVs to a phone (port 8766) |

## Usage

### 1. Start the resident server

Pays the ~1 minute model-loading cost once, then keeps serving requests.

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

Output is saved to `output/`.

### 2. Per-cut emotion-tag pipeline

Put per-cut text files and an emotion-tag JSON (`컷별_감정태그.json`) in the `컷별대본/` folder, then run:

```json
[
  {
    "file": "05_quiz2.txt",
    "emotion": "playful teasing",
    "instruct": "퀴즈를 내며 살짝 약올리는 말투로, 템포를 빠르게"
  }
]
```

```powershell
venv\Scripts\python.exe gen_all_cuts.py
```

Per-cut WAVs go to `output/cuts/`, and ~60-second merged parts to `output/parts/` (composition recorded in `parts_manifest.json`). If one cut sounds off, regenerate just that cut and re-merge its part — retakes are free and unlimited since everything runs locally.

## License

Use the code freely. The model (Qwen3-TTS) is Apache 2.0, so commercial use is allowed.
