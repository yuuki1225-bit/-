import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, APIC
import pygame
import os
import threading
import time
import io
import getpass

pygame.mixer.init()

class WMPStylePlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("Free音楽プレイヤー")
        self.root.geometry("950x650")
        self.root.configure(bg="#f0f0f0")

        self.music_files = []
        self.is_paused = False
        self.current_track_path = None
        self.track_length = 0
        self.album_art_img = None
        self.current_index = 0
        self.loop_enabled = tk.BooleanVar(value=False)
        self.intro_skip = 0  # 秒
        self.outro_skip = 1  # 秒

        # 左ナビ
        self.nav_frame = tk.Frame(root, width=200, bg="#e0e0e0")
        self.nav_frame.pack(side="left", fill="y")

        self.art_label = tk.Label(self.nav_frame, bg="#e0e0e0")
        self.art_label.pack(pady=10)

        self.track_label = tk.Label(self.nav_frame, text="", bg="#e0e0e0", font=("Segoe UI", 10), wraplength=180)
        self.track_label.pack(pady=5)

        # 右側
        self.main_frame = tk.Frame(root, bg="#ffffff")
        self.main_frame.pack(side="left", fill="both", expand=True)

        self.tree = ttk.Treeview(self.main_frame, columns=("ファイル名",), show="headings", height=12)
        self.tree.heading("ファイル名", text="ファイル名")
        self.tree.pack(fill="both", padx=10, pady=10)

        # コントロール
        self.controls_frame = tk.Frame(self.main_frame, bg="#ffffff")
        self.controls_frame.pack(pady=10)

        self.play_btn = tk.Button(self.controls_frame, text="▶ 再生", command=self.play_selected,
                                  bg="#0078D7", fg="white", font=("Segoe UI", 10), width=10)
        self.play_btn.grid(row=0, column=0, padx=5)

        self.pause_btn = tk.Button(self.controls_frame, text="⏸ 一時停止", command=self.pause_music,
                                   bg="#0078D7", fg="white", font=("Segoe UI", 10), width=10)
        self.pause_btn.grid(row=0, column=1, padx=5)

        self.stop_btn = tk.Button(self.controls_frame, text="■ 停止", command=self.stop_music,
                                  bg="#0078D7", fg="white", font=("Segoe UI", 10), width=10)
        self.stop_btn.grid(row=0, column=2, padx=5)

        self.loop_check = tk.Checkbutton(self.controls_frame, text="🔁 ループ再生", variable=self.loop_enabled,
                                         bg="#ffffff", font=("Segoe UI", 10))
        self.loop_check.grid(row=0, column=3, padx=5)

        # シークバー
        self.seek_var = tk.DoubleVar()
        self.seek_bar = ttk.Scale(self.main_frame, from_=0, to=100, orient="horizontal",
                                  variable=self.seek_var, length=600)
        self.seek_bar.pack(pady=10)
        self.seek_bar.bind("<ButtonRelease-1>", self.seek_music)

        # 音量
        self.volume_var = tk.DoubleVar(value=0.5)
        self.volume_slider = ttk.Scale(self.main_frame, from_=0, to=1, orient="horizontal",
                                       variable=self.volume_var, command=self.set_volume, length=200)
        self.volume_slider.pack(pady=5)

        self.load_music_folder()
        self.monitor_playback()

    def load_music_folder(self):
        username = getpass.getuser()
        music_path = os.path.join("C:\\Users", username, "Music")
        self.music_files = []

        for root_dir, _, files in os.walk(music_path):
            for file in files:
                if file.lower().endswith(".mp3"):
                    full_path = os.path.join(root_dir, file)
                    self.music_files.append(full_path)
                    self.tree.insert("", "end", values=(file,))

    def play_selected(self):
        selected = self.tree.selection()
        if selected:
            self.current_index = self.tree.index(selected[0])
            self.play_track(self.current_index)

    def play_track(self, index):
        if 0 <= index < len(self.music_files):
            full_path = self.music_files[index]
            self.current_track_path = full_path
            self.track_length = self.get_track_length(full_path)
            if self.track_length > self.intro_skip + self.outro_skip:
                pygame.mixer.music.load(full_path)
                pygame.mixer.music.play(start=self.intro_skip)
            else:
                pygame.mixer.music.load(full_path)
                pygame.mixer.music.play()
            pygame.mixer.music.set_volume(self.volume_var.get())
            self.seek_bar.config(to=self.track_length)
            self.start_seek_updater()
            self.track_label.config(text=os.path.basename(full_path))
            self.display_album_art(full_path)
            self.is_paused = False
            self.pause_btn.config(text="⏸ 一時停止")

    def pause_music(self):
        if self.is_paused:
            pygame.mixer.music.unpause()
            self.pause_btn.config(text="⏸ 一時停止")
            self.is_paused = False
        else:
            pygame.mixer.music.pause()
            self.pause_btn.config(text="▶ 再開")
            self.is_paused = True

    def stop_music(self):
        pygame.mixer.music.stop()
        self.pause_btn.config(text="⏸ 一時停止")
        self.is_paused = False
        self.current_track_path = None
        self.seek_var.set(0)
        self.track_label.config(text="")
        self.art_label.config(image="")

    def seek_music(self, event):
        if self.track_length > 0 and self.current_track_path:
            pos = self.seek_var.get()
            pygame.mixer.music.load(self.current_track_path)
            pygame.mixer.music.play(start=pos)
            pygame.mixer.music.set_volume(self.volume_var.get())
            self.is_paused = False
            self.pause_btn.config(text="⏸ 一時停止")

    def set_volume(self, value):
        pygame.mixer.music.set_volume(float(value))

    def get_track_length(self, path):
        try:
            audio = MP3(path)
            return int(audio.info.length)
        except:
            return 100

    def start_seek_updater(self):
        def update():
            while pygame.mixer.music.get_busy():
                if not self.is_paused:
                    try:
                        pos = pygame.mixer.music.get_pos() / 1000
                        self.seek_var.set(pos)
                    except:
                        pass
                time.sleep(1)
        threading.Thread(target=update, daemon=True).start()

    def monitor_playback(self):
        def monitor():
            was_playing = False
            while True:
                is_playing = pygame.mixer.music.get_busy()
                if self.current_track_path and not self.is_paused:
                    if was_playing and not is_playing:
                        if self.loop_enabled.get():
                            self.play_track(self.current_index)
                        else:
                            self.current_index = (self.current_index + 1) % len(self.music_files)
                            self.play_track(self.current_index)
                    was_playing = is_playing
                time.sleep(0.1)
        threading.Thread(target=monitor, daemon=True).start()

    def display_album_art(self, path):
        try:
            tags = ID3(path)
            for tag in tags.values():
                if isinstance(tag, APIC):
                    img_data = tag.data
                    image = Image.open(io.BytesIO(img_data))
                    image = image.resize((160, 160))
                    self.album_art_img = ImageTk.PhotoImage(image)
                    self.art_label.config(image=self.album_art_img)
                    return
        except:
            self.art_label.config(image="")

if __name__ == "__main__":
    root = tk.Tk()
    app = WMPStylePlayer(root)
    root.mainloop()
