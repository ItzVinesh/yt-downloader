import os
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    import yt_dlp
except ImportError as exc:
    raise SystemExit(
        "yt-dlp is not installed.\n"
        "Install requirements with:\n\n"
        "pip install -r requirements.txt"
    ) from exc

APP_NAME = "Max Quality YouTube Downloader"


class DownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("820x560")
        self.root.minsize(780, 540)
        self.root.configure(bg="#101010")

        self.downloading = False
        self.last_ui_update = 0.0

        self.style = ttk.Style(self.root)
        self.apply_theme()

        default_path = os.path.join(os.path.expanduser("~"), "Downloads", "YouTube")

        try:
            os.makedirs(default_path, exist_ok=True)
        except Exception:
            default_path = os.path.expanduser("~")

        self.url_var = tk.StringVar()
        self.path_var = tk.StringVar(value=default_path)
        self.cookies_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="Ready.")
        self.ffmpeg_var = tk.StringVar(value=self.get_ffmpeg_status_text())

        self.build_ui()
        self.update_status(self.get_ffmpeg_status_text(), "#4fc3f7")

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def apply_theme(self):
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        self.style.configure(".", font=("Segoe UI", 10))

        self.style.configure(
            "TFrame",
            background="#101010"
        )

        self.style.configure(
            "TLabel",
            background="#101010",
            foreground="#f2f2f2"
        )

        self.style.configure(
            "Header.TLabel",
            font=("Segoe UI", 18, "bold"),
            foreground="#ff5252"
        )

        self.style.configure(
            "Sub.TLabel",
            font=("Segoe UI", 9),
            foreground="#a5a5a5"
        )

        self.style.configure(
            "TEntry",
            fieldbackground="#1d1d1d",
            foreground="#ffffff",
            insertcolor="#ffffff"
        )

        self.style.configure(
            "TButton",
            background="#262626",
            foreground="#ffffff",
            padding=8
        )

        self.style.map(
            "TButton",
            background=[("active", "#333333"), ("disabled", "#1b1b1b")],
            foreground=[("disabled", "#8a8a8a")]
        )

        self.style.configure(
            "Accent.TButton",
            background="#e53935",
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            padding=10
        )

        self.style.map(
            "Accent.TButton",
            background=[("active", "#ff5252"), ("disabled", "#572120")],
            foreground=[("disabled", "#d7d7d7")]
        )

        self.style.configure(
            "Red.Horizontal.TProgressbar",
            troughcolor="#232323",
            background="#e53935",
            bordercolor="#232323",
            lightcolor="#ff6659",
            darkcolor="#b71c1c"
        )

    def build_ui(self):
        main = ttk.Frame(self.root, padding=20)
        main.pack(fill="both", expand=True)

        main.columnconfigure(1, weight=1)

        # Header
        ttk.Label(
            main,
            text=APP_NAME,
            style="Header.TLabel"
        ).grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w"
        )

        ttk.Label(
            main,
            text="Downloads best available YouTube quality. Supports cookies for Members-Only / Age-Restricted videos.",
            style="Sub.TLabel"
        ).grid(
            row=1,
            column=0,
            columnspan=4,
            sticky="w",
            pady=(2, 18)
        )

        # YouTube URL
        ttk.Label(
            main,
            text="YouTube URL"
        ).grid(
            row=2,
            column=0,
            sticky="w",
            pady=6
        )

        self.url_entry = ttk.Entry(
            main,
            textvariable=self.url_var
        )

        self.url_entry.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=(10, 6),
            pady=6
        )

        self.paste_btn = ttk.Button(
            main,
            text="Paste",
            command=self.paste_url,
            width=9
        )

        self.paste_btn.grid(
            row=2,
            column=2,
            padx=2
        )

        self.clear_btn = ttk.Button(
            main,
            text="Clear",
            command=self.clear_url,
            width=9
        )

        self.clear_btn.grid(
            row=2,
            column=3,
            padx=(2, 0)
        )

        # Save folder
        ttk.Label(
            main,
            text="Save folder"
        ).grid(
            row=3,
            column=0,
            sticky="w",
            pady=6
        )

        self.path_entry = ttk.Entry(
            main,
            textvariable=self.path_var
        )

        self.path_entry.grid(
            row=3,
            column=1,
            sticky="ew",
            padx=(10, 6),
            pady=6
        )

        self.browse_btn = ttk.Button(
            main,
            text="Browse",
            command=self.browse_folder,
            width=9
        )

        self.browse_btn.grid(
            row=3,
            column=2,
            padx=2
        )

        self.open_btn = ttk.Button(
            main,
            text="Open",
            command=self.open_folder,
            width=9
        )

        self.open_btn.grid(
            row=3,
            column=3,
            padx=(2, 0)
        )

        # Cookies file
        ttk.Label(
            main,
            text="Cookies file"
        ).grid(
            row=4,
            column=0,
            sticky="w",
            pady=6
        )

        self.cookies_entry = ttk.Entry(
            main,
            textvariable=self.cookies_var
        )

        self.cookies_entry.grid(
            row=4,
            column=1,
            sticky="ew",
            padx=(10, 6),
            pady=6
        )

        self.cookies_btn = ttk.Button(
            main,
            text="Load",
            command=self.browse_cookies,
            width=9
        )

        self.cookies_btn.grid(
            row=4,
            column=2,
            padx=2
        )

        self.clear_cookies_btn = ttk.Button(
            main,
            text="Clear",
            command=self.clear_cookies,
            width=9
        )

        self.clear_cookies_btn.grid(
            row=4,
            column=3,
            padx=(2, 0)
        )

        ttk.Label(
            main,
            text="Optional: Load cookies.txt for Members-Only or Age-Restricted videos.",
            style="Sub.TLabel"
        ).grid(
            row=5,
            column=0,
            columnspan=4,
            sticky="w",
            pady=(0, 12)
        )

        # Download button
        self.download_btn = ttk.Button(
            main,
            text="Download Max Quality",
            style="Accent.TButton",
            command=self.start_download
        )

        self.download_btn.grid(
            row=6,
            column=0,
            columnspan=4,
            sticky="ew",
            pady=(12, 10)
        )

        # Progress bar
        self.progress = ttk.Progressbar(
            main,
            style="Red.Horizontal.TProgressbar",
            orient="horizontal",
            mode="determinate",
            maximum=100
        )

        self.progress.grid(
            row=7,
            column=0,
            columnspan=4,
            sticky="ew",
            pady=(4, 8)
        )

        # Status label
        self.status_label = tk.Label(
            main,
            textvariable=self.status_var,
            bg="#101010",
            fg="#4fc3f7",
            anchor="w",
            justify="left",
            font=("Segoe UI", 9)
        )

        self.status_label.grid(
            row=8,
            column=0,
            columnspan=4,
            sticky="w"
        )

        # FFmpeg status
        self.ffmpeg_label = tk.Label(
            main,
            textvariable=self.ffmpeg_var,
            bg="#101010",
            fg="#9e9e9e",
            anchor="w",
            font=("Segoe UI", 9)
        )

        self.ffmpeg_label.grid(
            row=9,
            column=0,
            columnspan=4,
            sticky="w",
            pady=(18, 0)
        )

        self.input_widgets = [
            self.url_entry,
            self.path_entry,
            self.cookies_entry,
            self.paste_btn,
            self.clear_btn,
            self.browse_btn,
            self.open_btn,
            self.cookies_btn,
            self.clear_cookies_btn,
            self.download_btn
        ]

    def get_ffmpeg_status_text(self):
        if shutil.which("ffmpeg"):
            return "FFmpeg: Found. High-quality separate video + audio merging is enabled."
        return "FFmpeg: Not found. Install FFmpeg and add it to PATH for maximum quality."

    def update_status(self, text, color="#4fc3f7"):
        self.status_var.set(text)
        self.status_label.config(fg=color)

    def paste_url(self):
        try:
            clipboard_text = self.root.clipboard_get().strip()
        except tk.TclError:
            clipboard_text = ""

        self.url_entry.delete(0, tk.END)
        self.url_entry.insert(0, clipboard_text)

    def clear_url(self):
        self.url_entry.delete(0, tk.END)

    def clear_cookies(self):
        self.cookies_var.set("")

    def browse_folder(self):
        selected_folder = filedialog.askdirectory(
            title="Select Save Folder",
            initialdir=self.path_var.get() or os.path.expanduser("~")
        )

        if selected_folder:
            self.path_var.set(selected_folder)

    def browse_cookies(self):
        selected_file = filedialog.askopenfilename(
            title="Select cookies.txt file",
            filetypes=[
                ("Cookies text file", "*.txt"),
                ("All files", "*.*")
            ]
        )

        if selected_file:
            self.cookies_var.set(selected_file)

    def open_folder(self):
        folder = self.path_var.get().strip()

        if not folder:
            messagebox.showwarning(
                "Missing Folder",
                "Please set a save folder first."
            )
            return

        try:
            os.makedirs(folder, exist_ok=True)
        except Exception as exc:
            messagebox.showerror(
                "Error",
                f"Could not create/open folder:\n{exc}"
            )
            return

        try:
            if sys.platform.startswith("win"):
                os.startfile(folder)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", folder])
            else:
                subprocess.Popen(["xdg-open", folder])
        except Exception as exc:
            messagebox.showerror(
                "Error",
                f"Could not open folder:\n{exc}"
            )

    def set_controls_state(self, enabled):
        state = tk.NORMAL if enabled else tk.DISABLED

        for widget in self.input_widgets:
            try:
                widget.configure(state=state)
            except tk.TclError:
                pass

    def start_download(self):
        if self.downloading:
            return

        url = self.url_var.get().strip()
        save_path = self.path_var.get().strip()
        cookies_path = self.cookies_var.get().strip()

        if not url:
            messagebox.showwarning(
                "Missing URL",
                "Please paste a YouTube URL first."
            )
            return

        if not url.lower().startswith(("http://", "https://")):
            messagebox.showwarning(
                "Invalid URL",
                "Please enter a valid http/https YouTube URL."
            )
            return

        if not save_path:
            messagebox.showwarning(
                "Missing Folder",
                "Please choose a save folder."
            )
            return

        try:
            os.makedirs(save_path, exist_ok=True)
        except Exception as exc:
            messagebox.showerror(
                "Folder Error",
                f"Could not create save folder:\n{exc}"
            )
            return

        if cookies_path and not os.path.isfile(cookies_path):
            messagebox.showerror(
                "Invalid Cookies File",
                "The selected cookies file does not exist.\n\n"
                "Please select a valid cookies.txt file."
            )
            return

        self.downloading = True
        self.last_ui_update = 0.0
        self.progress["value"] = 0
        self.set_controls_state(False)

        if cookies_path:
            self.update_status("Starting download using account cookies...", "#4fc3f7")
        else:
            self.update_status("Starting download...", "#4fc3f7")

        worker = threading.Thread(
            target=self.download_worker,
            args=(url, save_path, cookies_path),
            daemon=True
        )
        worker.start()

    def download_worker(self, url, save_path, cookies_path):
        ffmpeg_available = shutil.which("ffmpeg") is not None

        ydl_opts = {
            "outtmpl": os.path.join(save_path, "%(title)s [%(id)s].%(ext)s"),
            "progress_hooks": [self.progress_hook],
            "noplaylist": True,
            "windowsfilenames": True,
            "quiet": True,
            "no_warnings": True
        }

        # Use cookies if provided.
        # This is required for Members-Only videos and often helps with Age-Restricted videos.
        if cookies_path and os.path.isfile(cookies_path):
            ydl_opts["cookiefile"] = cookies_path

        if ffmpeg_available:
            ydl_opts.update(
                {
                    "format": "bv*+ba/b",
                    "merge_output_format": "mp4",
                    "format_sort": ["res", "fps", "vbr", "abr"]
                }
            )
        else:
            # Without FFmpeg, separate best video + best audio cannot be merged reliably.
            # Fall back to the best single file available.
            ydl_opts.update(
                {
                    "format": "best"
                }
            )

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            self.root.after(0, self.on_download_success)

        except Exception as exc:
            self.root.after(
                0,
                lambda err=str(exc): self.on_download_error(err)
            )

        finally:
            self.root.after(0, self.on_download_finished)

    def progress_hook(self, d):
        status = d.get("status")

        if status == "downloading":
            total_bytes = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded_bytes = d.get("downloaded_bytes", 0)

            percent = (downloaded_bytes / total_bytes * 100) if total_bytes else 0.0

            speed = d.get("speed")
            speed_text = f"{self.format_bytes(speed)}/s" if speed else "N/A"

            eta = d.get("eta")
            eta_text = self.format_seconds(eta) if eta is not None else "--"

            now = time.time()

            if now - self.last_ui_update >= 0.15:
                self.last_ui_update = now

                self.root.after(
                    0,
                    lambda p=percent, s=speed_text, e=eta_text: self.update_progress_ui(
                        p,
                        s,
                        e
                    )
                )

        elif status == "finished":
            self.root.after(0, self.update_finished_ui)

    def update_progress_ui(self, percent, speed_text, eta_text):
        self.progress["value"] = percent

        self.update_status(
            f"Downloading: {percent:.1f}% | Speed: {speed_text} | ETA: {eta_text}",
            "#4fc3f7"
        )

    def update_finished_ui(self):
        self.progress["value"] = 100
        self.update_status(
            "Download complete. Processing/merging media...",
            "#ffb74d"
        )

    def on_download_success(self):
        self.progress["value"] = 100
        self.update_status("Download completed successfully.", "#66bb6a")

        messagebox.showinfo(
            "Download Complete",
            "Download completed using the best available quality.\n\nCheck your save folder."
        )

    def on_download_error(self, error_message):
        self.update_status("Download failed.", "#ef5350")

        hint = ""
        lower_error = error_message.lower()

        if "members-only" in lower_error or "join this channel" in lower_error:
            hint = (
                "\n\nThis video appears to be Members-Only.\n"
                "Load a cookies.txt file from a YouTube account that has an active membership "
                "for this channel."
            )

        elif (
            "sign in to confirm your age" in lower_error
            or "age-restricted" in lower_error
            or "confirm your age" in lower_error
        ):
            hint = (
                "\n\nThis video appears to be Age-Restricted.\n"
                "Load a cookies.txt file from a logged-in YouTube account that can view "
                "age-restricted content."
            )

        if "cookie" in lower_error:
            hint += (
                "\n\nYour cookies file may be expired or invalid.\n"
                "Export fresh cookies while logged into YouTube and try again."
            )

        messagebox.showerror(
            "Download Error",
            f"Download failed:\n\n{error_message}{hint}"
        )

    def on_download_finished(self):
        self.downloading = False
        self.set_controls_state(True)

    def on_close(self):
        if self.downloading:
            if not messagebox.askokcancel(
                "Exit",
                "A download is currently running.\n\nAre you sure you want to exit?"
            ):
                return

        self.root.destroy()

    @staticmethod
    def format_bytes(value):
        if value is None:
            return "N/A"

        value = float(value)

        for unit in ("B", "KB", "MB", "GB", "TB"):
            if value < 1024.0:
                return f"{value:.2f} {unit}"

            value /= 1024.0

        return f"{value:.2f} PB"

    @staticmethod
    def format_seconds(seconds):
        if seconds is None:
            return "--"

        seconds = int(seconds)

        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60

        if hours:
            return f"{hours}h {minutes}m {secs}s"

        if minutes:
            return f"{minutes}m {secs}s"

        return f"{secs}s"


def main():
    root = tk.Tk()
    DownloaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()