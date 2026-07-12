# 컷별 대본 전체 생성 → 1분 단위 파트로 병합
# 상주 서버(127.0.0.1:8765) 필요. 컷별 wav는 output\cuts\, 파트는 output\parts\에 저장.
import json
import os
import numpy as np
import requests
import soundfile as sf

BASE = os.path.dirname(os.path.abspath(__file__))
CUTS_DIR = f"{BASE}/컷별대본"
OUT_CUTS = f"{BASE}/output/cuts"
OUT_PARTS = f"{BASE}/output/parts"
PART_TARGET_SEC = 60

os.makedirs(OUT_CUTS, exist_ok=True)
os.makedirs(OUT_PARTS, exist_ok=True)

with open(f"{CUTS_DIR}/컷별_감정태그.json", encoding="utf-8-sig") as f:
    tags = json.load(f)

# 1) 컷별 생성
cut_files = []
for tag in tags:
    name = tag["file"].replace(".txt", "")
    with open(f"{CUTS_DIR}/{tag['file']}", encoding="utf-8-sig") as f:
        text = f.read().strip()
    r = requests.post(
        "http://127.0.0.1:8765/tts",
        json={
            "texts": [text],
            "speaker": "sohee",
            "instruct": tag["instruct"],
            "filename": f"cuts/{name}.wav",
        },
        timeout=600,
    )
    r.raise_for_status()
    res = r.json()
    cut_files.append((name, res["path"], res["duration_sec"]))
    print(f"{name}: {res['duration_sec']}초 [{tag['emotion']}]", flush=True)

# 2) 1분 단위 파트 병합 (누적 60초 넘으면 파트 마감)
part_idx = 1
buf = []
buf_sec = 0.0
sr = None
manifest = []

def flush_part():
    global part_idx, buf, buf_sec
    if not buf:
        return
    audio = np.concatenate(buf)
    path = f"{OUT_PARTS}/part_{part_idx:02d}.wav"
    sf.write(path, audio, sr)
    manifest.append({"part": f"part_{part_idx:02d}.wav", "cuts": [c for c in current_cuts], "sec": round(len(audio) / sr, 1)})
    print(f"part_{part_idx:02d}.wav 저장 ({round(len(audio)/sr, 1)}초): {', '.join(current_cuts)}", flush=True)
    part_idx += 1
    buf = []
    buf_sec = 0.0
    current_cuts.clear()

current_cuts = []
for name, path, dur in cut_files:
    data, sr = sf.read(path)
    buf.append(data)
    buf_sec += dur
    current_cuts.append(name)
    if buf_sec >= PART_TARGET_SEC:
        flush_part()
flush_part()

with open(f"{OUT_PARTS}/parts_manifest.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

total = sum(d for _, _, d in cut_files)
print(f"완료: 컷 {len(cut_files)}개, 총 {round(total/60, 1)}분, 파트 {part_idx - 1}개", flush=True)
