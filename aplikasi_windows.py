import os
import sys
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import yt_dlp

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUNTIME_DIR = os.path.join(BASE_DIR, "runtime")
if os.path.isdir(RUNTIME_DIR):
    os.environ["PATH"] = RUNTIME_DIR + os.pathsep + os.environ.get("PATH", "")

DEFAULT_FOLDER = os.path.join(os.path.expanduser("~"), "Downloads", "Pengunduh Video Areza")
os.makedirs(DEFAULT_FOLDER, exist_ok=True)

BROWSER_MAP = {
    "Tanpa Login (Publik)": None,
    "Chrome": "chrome",
    "Edge": "edge",
    "Firefox": "firefox",
    "Brave": "brave",
}


class AplikasiAreza:
    def __init__(self, root):
        self.root = root
        self.root.title("Pengunduh Video & Foto Areza - Full HD Windows 11")
        self.root.geometry("620x740")
        self.root.minsize(540, 660)
        self.root.configure(bg="#0f172a")

        self.folder_simpan = DEFAULT_FOLDER
        self.sedang_proses = False
        self.var_browser = tk.StringVar(value="Tanpa Login (Publik)")

        self.bangun_tampilan()

    def bangun_tampilan(self):
        card = tk.Frame(
            self.root,
            bg="#1e293b",
            highlightbackground="#334155",
            highlightthickness=1,
            padx=24,
            pady=22,
        )
        card.pack(fill="both", expand=True, padx=18, pady=18)

        badge_frame = tk.Frame(card, bg="#1e293b")
        badge_frame.pack(pady=(0, 10))
        for nama in ["YouTube FHD", "TikTok", "IG Foto & Video", "FB Foto & Video"]:
            lbl = tk.Label(
                badge_frame,
                text=nama,
                bg="#0f172a",
                fg="#94a3b8",
                font=("Segoe UI", 9, "bold"),
                padx=10,
                pady=3,
            )
            lbl.pack(side="left", padx=4)

        title_frame = tk.Frame(card, bg="#1e293b")
        title_frame.pack()
        tk.Label(
            title_frame,
            text="Pengunduh Media ",
            bg="#1e293b",
            fg="#f8fafc",
            font=("Segoe UI", 18, "bold"),
        ).pack(side="left")
        tk.Label(
            title_frame,
            text="Areza",
            bg="#1e293b",
            fg="#3b82f6",
            font=("Segoe UI", 18, "bold"),
        ).pack(side="left")

        tk.Label(
            card,
            text="Tempel banyak link sekaligus lalu unduh otomatis video 1080p, foto, dan slide album tanpa batas kuota.",
            bg="#1e293b",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            wraplength=520,
        ).pack(pady=(4, 14))

        self.input_link = tk.Text(
            card,
            height=7,
            bg="#0f172a",
            fg="#f8fafc",
            insertbackground="#3b82f6",
            relief="flat",
            highlightbackground="#334155",
            highlightthickness=1,
            font=("Segoe UI", 10),
            padx=10,
            pady=10,
        )
        self.input_link.pack(fill="x")
        self.input_link.bind("<KeyRelease>", lambda e: self.perbarui_jumlah())

        toolbar = tk.Frame(card, bg="#1e293b")
        toolbar.pack(fill="x", pady=(8, 10))

        self.lbl_jumlah = tk.Label(
            toolbar,
            text="0 tautan terdeteksi",
            bg="#1e293b",
            fg="#94a3b8",
            font=("Segoe UI", 9),
        )
        self.lbl_jumlah.pack(side="left")

        btn_hapus = tk.Button(
            toolbar,
            text="Hapus",
            command=self.bersihkan_input,
            bg="#334155",
            fg="#f8fafc",
            activebackground="#475569",
            activeforeground="#ffffff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=5,
            cursor="hand2",
        )
        btn_hapus.pack(side="right", padx=(6, 0))

        btn_tempel = tk.Button(
            toolbar,
            text="+ Tempel Link",
            command=self.tempel_link,
            bg="#334155",
            fg="#f8fafc",
            activebackground="#475569",
            activeforeground="#ffffff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=5,
            cursor="hand2",
        )
        btn_tempel.pack(side="right")

        cookie_box = tk.Frame(
            card,
            bg="#0f172a",
            highlightbackground="#334155",
            highlightthickness=1,
            padx=10,
            pady=6,
        )
        cookie_box.pack(fill="x", pady=(0, 8))

        tk.Label(
            cookie_box,
            text="Sesi Login Browser (opsional untuk foto IG/FB):",
            bg="#0f172a",
            fg="#cbd5e1",
            font=("Segoe UI", 8),
        ).pack(side="left")

        menu_browser = tk.OptionMenu(cookie_box, self.var_browser, *BROWSER_MAP.keys())
        menu_browser.config(
            bg="#334155",
            fg="#f8fafc",
            activebackground="#475569",
            activeforeground="#ffffff",
            highlightthickness=0,
            relief="flat",
            font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        )
        menu_browser["menu"].config(bg="#1e293b", fg="#f8fafc", font=("Segoe UI", 8))
        menu_browser.pack(side="right")

        folder_box = tk.Frame(
            card,
            bg="#0f172a",
            highlightbackground="#334155",
            highlightthickness=1,
            padx=10,
            pady=8,
        )
        folder_box.pack(fill="x", pady=(0, 12))

        self.lbl_folder = tk.Label(
            folder_box,
            text="Simpan ke: " + self.folder_simpan,
            bg="#0f172a",
            fg="#cbd5e1",
            font=("Segoe UI", 8),
            anchor="w",
        )
        self.lbl_folder.pack(side="left", fill="x", expand=True)

        tk.Button(
            folder_box,
            text="Buka Folder",
            command=self.buka_folder,
            bg="#334155",
            fg="#f8fafc",
            relief="flat",
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=3,
            cursor="hand2",
        ).pack(side="right", padx=(6, 0))

        tk.Button(
            folder_box,
            text="Ubah",
            command=self.pilih_folder,
            bg="#334155",
            fg="#f8fafc",
            relief="flat",
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=3,
            cursor="hand2",
        ).pack(side="right")

        self.btn_unduh = tk.Button(
            card,
            text="Unduh Semua Sesuai Antrian",
            command=self.mulai_antrian,
            bg="#2563eb",
            fg="#ffffff",
            activebackground="#1d4ed8",
            activeforeground="#ffffff",
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            pady=11,
            cursor="hand2",
        )
        self.btn_unduh.pack(fill="x")

        self.log_box = tk.Text(
            card,
            height=9,
            bg="#0f172a",
            fg="#cbd5e1",
            relief="flat",
            highlightbackground="#334155",
            highlightthickness=1,
            font=("Segoe UI", 9),
            padx=10,
            pady=8,
            state="disabled",
        )
        self.log_box.pack(fill="both", expand=True, pady=(12, 10))
        self.log_box.tag_config("info", foreground="#94a3b8")
        self.log_box.tag_config("proses", foreground="#60a5fa")
        self.log_box.tag_config("sukses", foreground="#34d399")
        self.log_box.tag_config("gagal", foreground="#f87171")

        footer = tk.Frame(card, bg="#1e293b")
        footer.pack(fill="x")
        tk.Label(
            footer,
            text="Video & foto otomatis tersimpan di folder pilihanmu",
            bg="#1e293b",
            fg="#64748b",
            font=("Segoe UI", 8),
        ).pack(side="left")

        self.btn_update = tk.Button(
            footer,
            text="Perbarui Mesin Unduh",
            command=self.perbarui_mesin,
            bg="#1e293b",
            fg="#60a5fa",
            activebackground="#1e293b",
            activeforeground="#93c5fd",
            relief="flat",
            font=("Segoe UI", 8, "underline"),
            cursor="hand2",
        )
        self.btn_update.pack(side="right")

    def ambil_python_exe(self):
        python_exe = os.path.join(RUNTIME_DIR, "python.exe")
        return python_exe if os.path.exists(python_exe) else sys.executable

    def ambil_daftar_link(self):
        isi = self.input_link.get("1.0", "end")
        return [b.strip() for b in isi.splitlines() if b.strip().startswith("http")]

    def perbarui_jumlah(self):
        jumlah = len(self.ambil_daftar_link())
        self.lbl_jumlah.config(text=f"{jumlah} tautan terdeteksi")

    def tempel_link(self):
        try:
            teks = self.root.clipboard_get().strip()
            if not teks:
                return
            sekarang = self.input_link.get("1.0", "end").strip()
            gabung = f"{sekarang}\n{teks}" if sekarang else teks
            self.input_link.delete("1.0", "end")
            self.input_link.insert("1.0", gabung)
            self.perbarui_jumlah()
        except tk.TclError:
            self.input_link.focus()

    def bersihkan_input(self):
        if self.sedang_proses:
            return
        self.input_link.delete("1.0", "end")
        self.perbarui_jumlah()
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")

    def pilih_folder(self):
        folder = filedialog.askdirectory(initialdir=self.folder_simpan)
        if folder:
            self.folder_simpan = folder
            self.lbl_folder.config(text="Simpan ke: " + self.folder_simpan)

    def buka_folder(self):
        os.makedirs(self.folder_simpan, exist_ok=True)
        os.startfile(self.folder_simpan)

    def tulis_log(self, teks, tag="info", ganti_baris_terakhir=False):
        self.log_box.config(state="normal")
        if ganti_baris_terakhir:
            self.log_box.delete("end-2l", "end-1l")
        self.log_box.insert("end", teks + "\n", tag)
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def mulai_antrian(self):
        if self.sedang_proses:
            return
        daftar = self.ambil_daftar_link()
        if not daftar:
            messagebox.showinfo("Info", "Tempel minimal 1 link video atau foto dulu ya.")
            return

        self.sedang_proses = True
        self.btn_unduh.config(state="disabled", text="Lagi nyiapin antrian...")
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")

        browser_cookie = BROWSER_MAP.get(self.var_browser.get())
        threading.Thread(
            target=self.proses_unduh_antrian,
            args=(daftar, browser_cookie),
            daemon=True,
        ).start()

    def jalankan_yt_dlp(self, url, idx, total, browser_cookie):
        def hook_progres(d):
            if d.get("status") == "downloading":
                persen = d.get("_percent_str", "").strip()
                self.root.after(
                    0,
                    lambda: self.tulis_log(
                        f"[{idx}/{total}] Lagi mengunduh video... {persen}",
                        "proses",
                        ganti_baris_terakhir=True,
                    ),
                )
            elif d.get("status") == "finished":
                self.root.after(
                    0,
                    lambda: self.tulis_log(
                        f"[{idx}/{total}] Menggabungkan kualitas Full HD...",
                        "proses",
                        ganti_baris_terakhir=True,
                    ),
                )

        opsi = {
            "format": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best[ext=mp4]/best",
            "format_sort": ["res:1080", "vcodec:h264", "acodec:aac"],
            "merge_output_format": "mp4",
            "outtmpl": os.path.join(self.folder_simpan, "%(title).80B [%(id)s].%(ext)s"),
            "ffmpeg_location": RUNTIME_DIR if os.path.isdir(RUNTIME_DIR) else None,
            "progress_hooks": [hook_progres],
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "windowsfilenames": True,
        }
        if browser_cookie:
            opsi["cookiesfrombrowser"] = (browser_cookie,)

        try:
            with yt_dlp.YoutubeDL(opsi) as ydl:
                info = ydl.extract_info(url, download=True)
                judul = (info.get("title") or "Video")[:50]
                tanpa_video = info.get("vcodec") == "none"
            return True, judul, tanpa_video, ""
        except Exception as err:
            pesan = str(err).splitlines()[0][:70]
            return False, "", False, pesan

    def jalankan_gallery_dl(self, url, browser_cookie):
        perintah = [
            self.ambil_python_exe(),
            "-m",
            "gallery_dl",
            "-d",
            self.folder_simpan,
            "-o",
            "directory=[]",
        ]
        if browser_cookie:
            perintah.extend(["--cookies-from-browser", browser_cookie])
        perintah.append(url)

        try:
            hasil = subprocess.run(
                perintah,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            baris_out = [b.strip() for b in hasil.stdout.splitlines() if b.strip()]
            file_baru = [b for b in baris_out if not b.startswith("#") and not b.startswith("[")]
            if hasil.returncode == 0 and (len(file_baru) > 0 or len(baris_out) > 0):
                return True, len(file_baru), ""
            baris_err = [b.strip() for b in hasil.stderr.splitlines() if b.strip()]
            pesan = baris_err[-1][:70] if baris_err else "Media tidak ditemukan atau butuh login"
            return False, 0, pesan
        except Exception as err:
            return False, 0, str(err)[:70]

    def proses_unduh_antrian(self, daftar, browser_cookie):
        total = len(daftar)
        berhasil = 0

        for idx, url in enumerate(daftar, start=1):
            self.root.after(
                0,
                lambda i=idx: self.btn_unduh.config(text=f"Lagi ngunduh {i} dari {total}..."),
            )
            self.root.after(0, lambda i=idx, u=url: self.tulis_log(f"[{i}/{total}] Memeriksa: {u}", "proses"))

            url_kecil = url.lower()
            is_youtube = ("youtube.com" in url_kecil) or ("youtu.be" in url_kecil)
            is_foto_utama = any(
                kata in url_kecil
                for kata in ["instagram.com/p/", "/photo/", "facebook.com/photo", "photo.php", "/posts/", "/share/p/"]
            )

            sukses_item = False
            pesan_akhir = ""

            if is_youtube:
                ok, judul, _, err = self.jalankan_yt_dlp(url, idx, total, browser_cookie)
                if ok:
                    sukses_item = True
                    pesan_akhir = f"[{idx}/{total}] Selesai: {judul}.mp4"
                else:
                    pesan_akhir = f"[{idx}/{total}] Gagal: {err}"

            elif is_foto_utama:
                self.root.after(
                    0,
                    lambda i=idx: self.tulis_log(
                        f"[{i}/{total}] Mengunduh foto / slide album...",
                        "proses",
                        ganti_baris_terakhir=True,
                    ),
                )
                ok_foto, jml_foto, err_foto = self.jalankan_gallery_dl(url, browser_cookie)
                if ok_foto:
                    sukses_item = True
                    ket = f"{jml_foto} foto/media tersimpan" if jml_foto > 0 else "File sudah ada di folder"
                    pesan_akhir = f"[{idx}/{total}] Selesai: {ket}"
                else:
                    ok_vid, judul, _, err_vid = self.jalankan_yt_dlp(url, idx, total, browser_cookie)
                    if ok_vid:
                        sukses_item = True
                        pesan_akhir = f"[{idx}/{total}] Selesai: {judul}.mp4"
                    else:
                        pesan_akhir = f"[{idx}/{total}] Gagal: {err_foto or err_vid}"

            else:
                ok_vid, judul, tanpa_video, err_vid = self.jalankan_yt_dlp(url, idx, total, browser_cookie)
                if ok_vid and not tanpa_video:
                    sukses_item = True
                    pesan_akhir = f"[{idx}/{total}] Selesai: {judul}.mp4"
                else:
                    self.root.after(
                        0,
                        lambda i=idx: self.tulis_log(
                            f"[{i}/{total}] Mengambil foto / slide...",
                            "proses",
                            ganti_baris_terakhir=True,
                        ),
                    )
                    ok_foto, jml_foto, err_foto = self.jalankan_gallery_dl(url, browser_cookie)
                    if ok_foto:
                        sukses_item = True
                        ket = f"{jml_foto} foto/slide tersimpan" if jml_foto > 0 else "File sudah ada di folder"
                        pesan_akhir = f"[{idx}/{total}] Selesai: {ket}"
                    elif ok_vid:
                        sukses_item = True
                        pesan_akhir = f"[{idx}/{total}] Selesai audio slide: {judul}"
                    else:
                        pesan_akhir = f"[{idx}/{total}] Gagal: {err_vid or err_foto}"

            if sukses_item:
                berhasil += 1
                self.root.after(
                    0,
                    lambda p=pesan_akhir: self.tulis_log(p, "sukses", ganti_baris_terakhir=True),
                )
            else:
                saran = "" if browser_cookie else " (coba pilih browser di menu Sesi Login)"
                self.root.after(
                    0,
                    lambda p=pesan_akhir + saran: self.tulis_log(p, "gagal", ganti_baris_terakhir=True),
                )

        def selesai_semua():
            self.sedang_proses = False
            self.btn_unduh.config(state="normal", text="Unduh Semua Sesuai Antrian")
            self.tulis_log(f"\nSelesai! {berhasil} dari {total} tautan berhasil tersimpan.", "sukses")

        self.root.after(0, selesai_semua)

    def perbarui_mesin(self):
        if self.sedang_proses:
            return
        self.btn_update.config(state="disabled", text="Lagi memperbarui...")
        self.tulis_log("Memperbarui mesin unduh video & foto...", "proses")

        def jalankan_update():
            try:
                subprocess.run(
                    [self.ambil_python_exe(), "-m", "pip", "install", "-U", "yt-dlp[default]", "gallery-dl"],
                    check=True,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
                )
                self.root.after(0, lambda: self.tulis_log("Mesin unduh video & foto berhasil diperbarui!", "sukses"))
            except Exception:
                self.root.after(0, lambda: self.tulis_log("Gagal memperbarui mesin, cek koneksi internet kamu.", "gagal"))
            finally:
                self.root.after(0, lambda: self.btn_update.config(state="normal", text="Perbarui Mesin Unduh"))

        threading.Thread(target=jalankan_update, daemon=True).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiAreza(root)
    root.mainloop()
