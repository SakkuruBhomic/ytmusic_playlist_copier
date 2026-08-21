#!/usr/bin/env python3
"""
YouTube Music Playlist Copier

Paste a YouTube Music playlist URL, fetch the playlist entries, and:
- Copy song names to clipboard
- Export TXT
- Export CSV
- Optionally include artist names

Requirements:
    pip install -r requirements.txt

Run:
    python ytmusic_playlist_copier.py
"""

import csv
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    yt_dlp = None


APP_TITLE = "YouTube Music Playlist Copier"


class PlaylistCopierApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("820x620")
        self.root.minsize(700, 500)

        self.entries = []
        self.include_artist = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="Paste a YouTube Music playlist URL.")

        self._build_ui()

    def _build_ui(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)

        title = ttk.Label(
            outer,
            text="YouTube Music Playlist Copier",
            font=("Segoe UI", 18, "bold"),
        )
        title.pack(anchor="w")

        subtitle = ttk.Label(
            outer,
            text="Paste a playlist link and copy all song names in one click.",
        )
        subtitle.pack(anchor="w", pady=(2, 14))

        ttk.Label(outer, text="Playlist URL").pack(anchor="w")

        url_row = ttk.Frame(outer)
        url_row.pack(fill="x", pady=(5, 12))

        self.url_entry = ttk.Entry(url_row, font=("Segoe UI", 10))
        self.url_entry.pack(side="left", fill="x", expand=True)
        self.url_entry.focus_set()

        self.fetch_button = ttk.Button(
            url_row, text="Get Songs", command=self.fetch_playlist
        )
        self.fetch_button.pack(side="left", padx=(8, 0))

        options = ttk.Frame(outer)
        options.pack(fill="x", pady=(0, 10))

        ttk.Checkbutton(
            options,
            text="Include artist names",
            variable=self.include_artist,
            command=self.refresh_preview,
        ).pack(side="left")

        self.count_label = ttk.Label(options, text="Songs: 0")
        self.count_label.pack(side="right")

        self.text = tk.Text(
            outer,
            wrap="none",
            font=("Consolas", 10),
            height=22,
            undo=False,
        )
        self.text.pack(fill="both", expand=True)

        scroll_y = ttk.Scrollbar(outer, orient="vertical", command=self.text.yview)
        scroll_y.place(relx=0.975, rely=0.245, relheight=0.69)
        self.text.configure(yscrollcommand=scroll_y.set)

        buttons = ttk.Frame(outer)
        buttons.pack(fill="x", pady=(12, 0))

        self.copy_button = ttk.Button(
            buttons, text="Copy All", command=self.copy_all, state="disabled"
        )
        self.copy_button.pack(side="left")

        self.txt_button = ttk.Button(
            buttons, text="Save TXT", command=self.save_txt, state="disabled"
        )
        self.txt_button.pack(side="left", padx=(8, 0))

        self.csv_button = ttk.Button(
            buttons, text="Save CSV", command=self.save_csv, state="disabled"
        )
        self.csv_button.pack(side="left", padx=(8, 0))

        ttk.Label(
            buttons,
            textvariable=self.status_var,
            anchor="e",
        ).pack(side="right")

        self.root.bind("<Return>", lambda _event: self.fetch_playlist())

    def set_busy(self, busy: bool):
        state = "disabled" if busy else "normal"
        self.fetch_button.configure(state=state)
        self.url_entry.configure(state=state)

    def fetch_playlist(self):
        if yt_dlp is None:
            messagebox.showerror(
                "Missing dependency",
                "yt-dlp is not installed.\n\nRun:\npip install -r requirements.txt",
            )
            return

        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Missing URL", "Paste a YouTube Music playlist URL first.")
            return

        if "youtube.com/playlist" not in url and "music.youtube.com/playlist" not in url:
            messagebox.showwarning(
                "URL check",
                "That does not look like a YouTube Music playlist URL.\n\n"
                "Expected something like:\n"
                "https://music.youtube.com/playlist?list=..."
            )
            return

        self.set_busy(True)
        self.status_var.set("Fetching playlist...")
        self.text.delete("1.0", "end")
        self.count_label.configure(text="Songs: 0")

        thread = threading.Thread(
            target=self._fetch_worker,
            args=(url,),
            daemon=True,
        )
        thread.start()

    def _fetch_worker(self, url: str):
        opts = {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
            "extract_flat": True,
            "noplaylist": False,
        }

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)

            entries = info.get("entries") or []
            cleaned = []

            for entry in entries:
                if not entry:
                    continue

                title = (entry.get("title") or "").strip()
                artist = (
                    entry.get("artist")
                    or entry.get("creator")
                    or entry.get("uploader")
                    or ""
                ).strip()

                if title:
                    cleaned.append({"title": title, "artist": artist})

            # Keep playlist order and remove exact duplicate title+artist pairs.
            seen = set()
            unique = []
            for item in cleaned:
                key = (item["title"].casefold(), item["artist"].casefold())
                if key not in seen:
                    seen.add(key)
                    unique.append(item)

            self.root.after(0, lambda: self._fetch_done(unique))

        except Exception as exc:
            error_text = str(exc).strip() or "Unknown error."
            self.root.after(0, lambda: self._fetch_failed(error_text))

    def _fetch_done(self, entries):
        self.set_busy(False)
        self.entries = entries
        self.refresh_preview()

        if entries:
            self.status_var.set("Done.")
            self.copy_button.configure(state="normal")
            self.txt_button.configure(state="normal")
            self.csv_button.configure(state="normal")
        else:
            self.status_var.set("No songs found.")
            self.copy_button.configure(state="disabled")
            self.txt_button.configure(state="disabled")
            self.csv_button.configure(state="disabled")
            messagebox.showinfo(
                "No songs found",
                "The playlist was opened, but no song entries were returned.",
            )

    def _fetch_failed(self, error_text: str):
        self.set_busy(False)
        self.status_var.set("Failed.")
        self.entries = []
        self.copy_button.configure(state="disabled")
        self.txt_button.configure(state="disabled")
        self.csv_button.configure(state="disabled")

        messagebox.showerror(
            "Could not fetch playlist",
            "yt-dlp could not read this playlist.\n\n"
            f"Details:\n{error_text}\n\n"
            "Try updating yt-dlp with:\n"
            "pip install -U yt-dlp",
        )

    def format_lines(self):
        lines = []
        for item in self.entries:
            if self.include_artist.get() and item["artist"]:
                lines.append(f"{item['title']} — {item['artist']}")
            else:
                lines.append(item["title"])
        return lines

    def refresh_preview(self):
        lines = self.format_lines()
        self.text.delete("1.0", "end")
        if lines:
            self.text.insert("1.0", "\n".join(lines))
        self.count_label.configure(text=f"Songs: {len(self.entries)}")

    def copy_all(self):
        lines = self.format_lines()
        if not lines:
            return

        data = "\n".join(lines)
        self.root.clipboard_clear()
        self.root.clipboard_append(data)
        self.root.update()
        self.status_var.set(f"Copied {len(lines)} songs.")

    def save_txt(self):
        lines = self.format_lines()
        if not lines:
            return

        path = filedialog.asksaveasfilename(
            title="Save playlist as TXT",
            defaultextension=".txt",
            filetypes=[("Text file", "*.txt"), ("All files", "*.*")],
        )
        if not path:
            return

        Path(path).write_text("\n".join(lines), encoding="utf-8")
        self.status_var.set(f"Saved {len(lines)} songs.")

    def save_csv(self):
        if not self.entries:
            return

        path = filedialog.asksaveasfilename(
            title="Save playlist as CSV",
            defaultextension=".csv",
            filetypes=[("CSV file", "*.csv"), ("All files", "*.*")],
        )
        if not path:
            return

        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Song", "Artist"])
            for item in self.entries:
                writer.writerow([item["title"], item["artist"]])

        self.status_var.set(f"Saved {len(self.entries)} songs.")


def main():
    root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

    style = ttk.Style(root)
    try:
        style.theme_use("vista")
    except tk.TclError:
        pass

    PlaylistCopierApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
