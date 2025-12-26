import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import yt_dlp
import threading
import os

class VideoDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube & TikTok Video Downloader")
        self.root.geometry("700x600")
        self.root.resizable(False, False)

        # Variables
        self.output_dir = tk.StringVar(value=os.getcwd())
        self.video_url = tk.StringVar()
        self.video_limit = tk.IntVar(value=10)
        self.youtube_video = tk.BooleanVar(value=True)
        self.youtube_short = tk.BooleanVar(value=False)
        self.youtube_playlist = tk.BooleanVar(value=False)
        self.tiktok_short = tk.BooleanVar(value=True)
        self.total_videos = tk.IntVar(value=0)

        # Images
        self.youtube_logo = self.load_image("download.png", (50, 50))
        self.tiktok_logo = self.load_image("download.png", (50, 50))

        # Header Section
        tk.Label(root, text="Video Downloader", font=("Arial", 16, "bold")).pack(pady=10)
        header_frame = tk.Frame(root)
        header_frame.pack(pady=10)
        tk.Label(header_frame, image=self.youtube_logo).grid(row=0, column=0, padx=20)
        tk.Label(header_frame, image=self.tiktok_logo).grid(row=0, column=1, padx=20)

        # URL Input
        tk.Label(root, text="Video URL:").pack(pady=5)
        tk.Entry(root, textvariable=self.video_url, width=50).pack(pady=5)

        # Output Directory
        tk.Label(root, text="Output Directory:").pack(pady=5)
        dir_frame = tk.Frame(root)
        dir_frame.pack(pady=5)
        tk.Entry(dir_frame, textvariable=self.output_dir, width=40).grid(row=0, column=0, padx=5)
        tk.Button(dir_frame, text="Browse", command=self.browse_directory).grid(row=0, column=1, padx=5)

        # Video Options
        tk.Label(root, text="YouTube Options:").pack(pady=5)
        youtube_frame = tk.Frame(root)
        youtube_frame.pack(pady=5)
        tk.Checkbutton(youtube_frame, text="Videos", variable=self.youtube_video).grid(row=0, column=0, padx=10)
        tk.Checkbutton(youtube_frame, text="Shorts", variable=self.youtube_short).grid(row=0, column=1, padx=10)
        tk.Checkbutton(youtube_frame, text="Playlists", variable=self.youtube_playlist).grid(row=0, column=2, padx=10)

        tk.Label(root, text="TikTok Options:").pack(pady=5)
        tiktok_frame = tk.Frame(root)
        tiktok_frame.pack(pady=5)
        tk.Checkbutton(tiktok_frame, text="Short Videos", variable=self.tiktok_short).grid(row=0, column=0, padx=10)

        # Video Limit
        tk.Label(root, text="Limit Number of Videos:").pack(pady=5)
        tk.Entry(root, textvariable=self.video_limit, width=10).pack(pady=5)

        # Buttons
        button_frame = tk.Frame(root)
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="Check Videos", command=self.check_videos).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Download Videos", command=self.download_videos).grid(row=0, column=1, padx=10)

        # Status and Log
        tk.Label(root, text="Total Videos Found:").pack(pady=5)
        tk.Label(root, textvariable=self.total_videos, font=("Arial", 12, "bold")).pack(pady=5)
        self.log_text = tk.Text(root, height=10, width=70, state="disabled", bg="black", fg="white")
        self.log_text.pack(pady=10)

    def load_image(self, path, size):
        try:
            img = Image.open(path)
            img = img.resize(size, Image.ANTIALIAS)
            return ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"Error loading image: {e}")
            return None

    def browse_directory(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_dir.set(folder)

    def log_message(self, message, tag="info"):
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, message + "\n", tag)
        self.log_text.config(state="disabled")
        self.log_text.yview(tk.END)

    def check_videos(self):
        url = self.video_url.get().strip()
        if not url:
            messagebox.showerror("Error", "Please enter a video URL.")
            return

        ydl_opts = {
            "quiet": True,
            "dump_single_json": True,
            "extract_flat": True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if "entries" in info:
                    self.total_videos.set(len(info["entries"]))
                    self.log_message(f"Found {self.total_videos.get()} videos.")
                else:
                    self.total_videos.set(1)
                    self.log_message("Found 1 video.")
        except Exception as e:
            self.log_message(f"Error checking videos: {e}", "error")
            messagebox.showerror("Error", f"An error occurred: {e}")

    def download_videos(self):
        url = self.video_url.get().strip()
        output_dir = self.output_dir.get().strip()
        limit = self.video_limit.get()

        if not url:
            messagebox.showerror("Error", "Please enter a video URL.")
            return

        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        ydl_opts = {
            "format": "bestvideo+bestaudio/best",
            "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
            "quiet": False,
            "playlistend": limit,
            "progress_hooks": [self.progress_hook],
        }

        self.log_message("Starting download...")
        threading.Thread(target=self.run_yt_dlp, args=(ydl_opts, url)).start()

    def run_yt_dlp(self, ydl_opts, url):
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            self.log_message("Download completed successfully.", "success")
        except Exception as e:
            self.log_message(f"Error downloading videos: {e}", "error")
            messagebox.showerror("Error", f"An error occurred: {e}")

    def progress_hook(self, d):
        if d["status"] == "downloading":
            msg = f"Downloading: {d['_percent_str']} - {d['_speed_str']} - ETA: {d['_eta_str']}"
            self.log_message(msg, "info")
        elif d["status"] == "finished":
            self.log_message(f"Download finished: {d['filename']}", "success")

if __name__ == "__main__":
    root = tk.Tk()
    app = VideoDownloaderApp(root)
    root.mainloop()
