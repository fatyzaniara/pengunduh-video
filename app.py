from flask import Flask, render_template, request, Response, stream_with_context, jsonify
import yt_dlp
import requests

app = Flask(__name__)

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/api/unduh", methods=["POST"])
def unduh_video():
    data = request.get_json(silent=True) or {}
    url_video = (data.get("url") or "").strip()
    if not url_video:
        return jsonify({"error": "Tautan kosong"}), 400

    opsi = {
        "format": "best[ext=mp4]/best",
        "format_sort": ["res:1080", "vcodec:h264"],
        "quiet": True,
        "noplaylist": True,
    }
    try:
        with yt_dlp.YoutubeDL(opsi) as ydl:
            info = ydl.extract_info(url_video, download=False)
            tautan_langsung = info.get("url")
            headers = info.get("http_headers") or {}
            if not tautan_langsung:
                return jsonify({"error": "Video nggak ketemu"}), 400

            req_video = requests.get(
                tautan_langsung,
                headers=headers,
                cookies=ydl.cookiejar,
                stream=True,
                timeout=45,
            )
            req_video.raise_for_status()
            return Response(
                stream_with_context(req_video.iter_content(chunk_size=65536)),
                content_type=req_video.headers.get("Content-Type", "video/mp4"),
            )
    except Exception:
        return jsonify({"error": "Gagal unduh, pastiin video publik"}), 400

if __name__ == "__main__":
    app.run(debug=True)
