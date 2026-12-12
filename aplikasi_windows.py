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


class AplikasiAreza:
    def __init__(self, root):
        self.root = root
        self.root.title("Pengunduh Video Areza - Full HD Windows 11")
        self.root.geometry("620x690")
        self.root.minsize(540, 620)
        self.root.configure(bg="#0f172a")

        self.folder_simpan = DEFAULT_FOLDER
        self.sedang_proses = False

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
        for nama in ["YouTube FHD", "TikTok", "Instagram", "Facebook"]:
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
            text="Pengunduh Video ",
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
            text="Tempel banyak link sekaligus lalu unduh otomatis 1080p tanpa watermark dan tanpa batas kuota.",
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
        toolbar.pack(fill="x", pady=(8, 12))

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
            text="Video otomatis tersimpan di folder pilihanmu",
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
            messagebox.showinfo("Info", "Tempel minimal 1 link video dulu ya.")
            return

        self.sedang_proses = True
        self.btn_unduh.config(state="disabled", text="Lagi nyiapin antrian...")
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")

        threading.Thread(target=self.proses_unduh_antrian, args=(daftar,), daemon=True).start()

    def proses_unduh_antrian(self, daftar):
        total = len(daftar)
        berhasil = 0

        for idx, url in enumerate(daftar, start=1):
            self.root.after(
                0,
                lambda i=idx: self.btn_unduh.config(text=f"Lagi ngunduh {i} dari {total}..."),
            )
            self.root.after(0, lambda i=idx, u=url: self.tulis_log(f"[{i}/{total}] Memeriksa: {u}", "proses"))

            def hook_progres(d, nomor=idx):
                if d.get("status") == "downloading":
                    persen = d.get("_percent_str", "").strip()
                    self.root.after(
                        0,
                        lambda: self.tulis_log(
                            f"[{nomor}/{total}] Lagi mengunduh video... {persen}",
                            "proses",
                            ganti_baris_terakhir=True,
                        ),
                    )
                elif d.get("status") == "finished":
                    self.root.after(
                        0,
                        lambda: self.tulis_log(
                            f"[{nomor}/{total}] Menggabungkan kualitas Full HD...",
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

            try:
                with yt_dlp.YoutubeDL(opsi) as ydl:
                    info = ydl.extract_info(url, download=True)
                    judul = (info.get("title") or "Video")[:50]
                berhasil += 1
                self.root.after(
                    0,
                    lambda i=idx, j=judul: self.tulis_log(
                        f"[{i}/{total}] Selesai: {j}.mp4",
                        "sukses",
                        ganti_baris_terakhir=True,
                    ),
                )
            except Exception as err:
                pesan = str(err).splitlines()[0][:70]
                self.root.after(
                    0,
                    lambda i=idx, p=pesan: self.tulis_log(
                        f"[{i}/{total}] Gagal: {p}",
                        "gagal",
                        ganti_baris_terakhir=True,
                    ),
                )

        def selesai_semua():
            self.sedang_proses = False
            self.btn_unduh.config(state="normal", text="Unduh Semua Sesuai Antrian")
            self.tulis_log(f"\nSelesai! {berhasil} dari {total} video berhasil tersimpan.", "sukses")

        self.root.after(0, selesai_semua)

    def perbarui_mesin(self):
        if self.sedang_proses:
            return
        self.btn_update.config(state="disabled", text="Lagi memperbarui...")
        self.tulis_log("Memperbarui mesin unduh YouTube & sosial media...", "proses")

        def jalankan_update():
            python_exe = os.path.join(RUNTIME_DIR, "python.exe")
            if not os.path.exists(python_exe):
                python_exe = sys.executable
            try:
                subprocess.run(
                    [python_exe, "-m", "pip", "install", "-U", "yt-dlp[default]"],
                    check=True,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
                )
                self.root.after(0, lambda: self.tulis_log("Mesin unduh berhasil diperbarui ke versi terbaru!", "sukses"))
            except Exception:
                self.root.after(0, lambda: self.tulis_log("Gagal memperbarui mesin, cek koneksi internet kamu.", "gagal"))
            finally:
                self.root.after(0, lambda: self.btn_update.config(state="normal", text="Perbarui Mesin Unduh"))

        threading.Thread(target=jalankan_update, daemon=True).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiAreza(root)
    root.mainloop()
