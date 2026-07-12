# 생성된 wav를 폰에서 스트리밍으로 듣기 위한 간단한 웹서버 (포트 8766)
# output 폴더를 뒤져 오디오 플레이어 목록 페이지를 만든다. 새로고침하면 새 파일 반영.
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import quote

BASE = os.path.dirname(os.path.abspath(__file__))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE, **kwargs)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            rows = []
            for sub in ("output/parts", "output/cuts", "output", "."):
                d = os.path.join(BASE, sub)
                if not os.path.isdir(d):
                    continue
                wavs = sorted(f for f in os.listdir(d) if f.lower().endswith(".wav"))
                if not wavs:
                    continue
                rows.append(f"<h2>{sub}</h2>")
                for w in wavs:
                    src = quote(f"{sub}/{w}".replace("\\", "/"))
                    rows.append(
                        f'<div class="item"><div>{w}</div>'
                        f'<audio controls preload="none" src="/{src}"></audio></div>'
                    )
            html = (
                '<meta name="viewport" content="width=device-width, initial-scale=1">'
                "<style>body{font-family:sans-serif;margin:16px;background:#111;color:#eee}"
                "h2{margin:20px 0 8px;font-size:16px;color:#8cf}"
                ".item{margin:10px 0}audio{width:100%}</style>"
                "<h1>Qwen3-TTS 결과물</h1>"
                "<p>새 파일이 생기면 새로고침하세요.</p>" + "".join(rows)
            )
            body = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()


HTTPServer(("0.0.0.0", 8766), Handler).serve_forever()
