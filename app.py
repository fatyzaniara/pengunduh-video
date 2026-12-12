from flask import Flask, render_template, request, Response, stream_with_context
import yt_dlp
import requests

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    pesan_error = None
    if request.method == "POST":
        url_video = request.form.get("url")
        if url_video:
            opsi = {
                "format": "best[height<=1080][ext=mp4]/best[ext=mp4]/best",
                "quiet": True,
                "noplaylist": True,
            }
            try:
                with yt_dlp.YoutubeDL(opsi) as ydl:
                    info = ydl.extract_info(url_video, download=False)
                    tautan_langsung = info.get("url")
                    headers = info.get("http_headers") or {}
                    if tautan_langsung:
                        req_video = requests.get(
                            tautan_langsung,
                            headers=headers,
                            cookies=ydl.cookiejar,
                            stream=True,
                            timeout=30,
                        )
                        req_video.raise_for_status()
                        return Response(
                            stream_with_context(req_video.iter_content(chunk_size=65536)),
                            content_type=req_video.headers.get("Content-Type", "video/mp4"),
                            headers={
                                "Content-Disposition": 'attachment; filename="video-fhd.mp4"'
                            },
                        )
            except Exception:
                pesan_error = "Gagal memproses tautan. Pastikan video bersifat publik dan coba lagi."
    return render_template("index.html", error=pesan_error)

if __name__ == "__main__":
    app.run(debug=True)