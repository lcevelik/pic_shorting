import shutil
import threading
from datetime import datetime
from pathlib import Path

from PIL import Image, ExifTags
import tkinter as tk
from tkinter import filedialog, ttk, messagebox

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DND_AVAILABLE = True
except ImportError:
    DND_AVAILABLE = False

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".heic", ".tiff", ".tif", ".webp"}


def get_image_timestamp(path: Path) -> datetime:
    try:
        img = Image.open(path)
        exif = img._getexif()
        if exif:
            for tag_id, value in exif.items():
                if ExifTags.TAGS.get(tag_id) == "DateTimeOriginal":
                    return datetime.strptime(value, "%Y:%m:%d %H:%M:%S")
    except Exception:
        pass
    return datetime.fromtimestamp(path.stat().st_mtime)


def group_into_sessions(images: list[Path], time_gap_s: int) -> list[list[Path]]:
    if not images:
        return []

    timestamps = {p: get_image_timestamp(p) for p in images}
    sorted_images = sorted(images, key=lambda p: timestamps[p])

    sessions = [[sorted_images[0]]]
    for img in sorted_images[1:]:
        prev = sessions[-1][-1]
        gap = (timestamps[img] - timestamps[prev]).total_seconds()
        if gap >= time_gap_s:
            sessions.append([img])
        else:
            sessions[-1].append(img)

    return sessions


def copy_sessions(sessions: list[list[Path]], output_dir: Path, progress_cb=None):
    total = sum(len(s) for s in sessions)
    done = 0

    for i, session in enumerate(sessions, 1):
        first_ts = get_image_timestamp(session[0])
        folder_name = f"session_{i:03d}_{first_ts.strftime('%Y-%m-%d_%H-%M')}"
        dest = output_dir / folder_name
        dest.mkdir(parents=True, exist_ok=True)

        for img in session:
            shutil.copy2(img, dest / img.name)
            done += 1
            if progress_cb:
                progress_cb(done / total)


def scan_images(folder: Path) -> list[Path]:
    return [
        p for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    ]


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("PicSorter — Gaussian Splatting")
        self.root.resizable(False, False)
        self.sessions: list[list[Path]] = []
        self._build_ui()

    def _build_ui(self):
        pad = {"padx": 8, "pady": 4}

        frm_folders = tk.Frame(self.root)
        frm_folders.pack(fill="x", **pad)

        tk.Label(frm_folders, text="Input folder:", width=14, anchor="w").grid(row=0, column=0, sticky="w")
        self.input_var = tk.StringVar()
        self.input_entry = tk.Entry(frm_folders, textvariable=self.input_var, width=45)
        self.input_entry.grid(row=0, column=1, padx=(0, 4))
        tk.Button(frm_folders, text="Browse", command=self._browse_input).grid(row=0, column=2)

        tk.Label(frm_folders, text="Output folder:", width=14, anchor="w").grid(row=1, column=0, sticky="w", pady=(4, 0))
        self.output_var = tk.StringVar()
        self.output_entry = tk.Entry(frm_folders, textvariable=self.output_var, width=45)
        self.output_entry.grid(row=1, column=1, padx=(0, 4), pady=(4, 0))
        tk.Button(frm_folders, text="Browse", command=self._browse_output).grid(row=1, column=2, pady=(4, 0))

        frm_thresh = tk.Frame(self.root)
        frm_thresh.pack(fill="x", **pad)

        tk.Label(frm_thresh, text="Time gap threshold (s):").grid(row=0, column=0, sticky="w")
        self.time_gap_var = tk.IntVar(value=30)
        tk.Spinbox(frm_thresh, from_=1, to=3600, textvariable=self.time_gap_var, width=6).grid(row=0, column=1, padx=4, sticky="w")
        tk.Label(frm_thresh, text="  (new session starts after this many seconds of silence)", fg="gray").grid(row=0, column=2, sticky="w")

        tk.Button(self.root, text="Analyze", command=self._analyze, width=20).pack(pady=(8, 4))

        frm_results = tk.LabelFrame(self.root, text="Detected Sessions")
        frm_results.pack(fill="both", expand=True, padx=8, pady=4)

        self.results_text = tk.Text(frm_results, height=10, width=60, state="disabled", bg="#f5f5f5")
        scrollbar = tk.Scrollbar(frm_results, command=self.results_text.yview)
        self.results_text.configure(yscrollcommand=scrollbar.set)
        self.results_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.copy_btn = tk.Button(self.root, text="Sort & Copy", command=self._sort_and_copy, width=20, state="disabled")
        self.copy_btn.pack(pady=(8, 4))

        self.progress = ttk.Progressbar(self.root, length=400, mode="determinate")
        self.progress.pack(padx=8, pady=(0, 4))
        self.status_var = tk.StringVar(value="")
        tk.Label(self.root, textvariable=self.status_var, anchor="w").pack(padx=8, pady=(0, 8), fill="x")

        if DND_AVAILABLE:
            self.input_entry.drop_target_register(DND_FILES)
            self.input_entry.dnd_bind("<<Drop>>", self._on_drop)

    def _browse_input(self):
        path = filedialog.askdirectory(title="Select input folder")
        if path:
            self.input_var.set(path)

    def _browse_output(self):
        path = filedialog.askdirectory(title="Select output folder")
        if path:
            self.output_var.set(path)

    def _on_drop(self, event):
        self.input_var.set(event.data.strip().strip("{}"))

    def _set_results(self, text: str):
        self.results_text.configure(state="normal")
        self.results_text.delete("1.0", "end")
        self.results_text.insert("end", text)
        self.results_text.configure(state="disabled")

    def _analyze(self):
        input_path = Path(self.input_var.get().strip())
        if not input_path.is_dir():
            messagebox.showerror("Error", "Input folder is not valid.")
            return

        self.copy_btn.configure(state="disabled")
        self.status_var.set("Scanning...")
        self.root.update()

        images = scan_images(input_path)
        if not images:
            self._set_results("No images found in the selected folder.")
            self.status_var.set("")
            return

        self.status_var.set(f"Analyzing {len(images)} images...")
        self.root.update()

        try:
            self.sessions = group_into_sessions(images, self.time_gap_var.get())
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_var.set("")
            return

        lines = [f"Found {len(self.sessions)} session(s) across {len(images)} images:\n"]
        for i, session in enumerate(self.sessions, 1):
            ts = get_image_timestamp(session[0])
            lines.append(f"  Session {i:3d}: {len(session):4d} photos  ({ts.strftime('%Y-%m-%d %H:%M')})")
        self._set_results("\n".join(lines))
        self.status_var.set("Analysis complete. Review sessions, then click Sort & Copy.")
        self.copy_btn.configure(state="normal")

    def _sort_and_copy(self):
        output_path = Path(self.output_var.get().strip())
        if not output_path.is_dir():
            messagebox.showerror("Error", "Output folder is not valid.")
            return
        if not self.sessions:
            return

        self.copy_btn.configure(state="disabled")
        self.progress["value"] = 0

        def run():
            def on_progress(frac):
                pct = int(frac * 100)
                self.progress["value"] = pct
                self.status_var.set(f"Copying... {pct}%")
                self.root.update_idletasks()

            try:
                copy_sessions(self.sessions, output_path, progress_cb=on_progress)
                self.progress["value"] = 100
                self.status_var.set(f"Done! {len(self.sessions)} session folders created in {output_path}")
            except Exception as e:
                messagebox.showerror("Error", str(e))
                self.status_var.set("Error during copy.")
            finally:
                self.copy_btn.configure(state="normal")

        threading.Thread(target=run, daemon=True).start()


def main():
    if DND_AVAILABLE:
        root = TkinterDnD.Tk()
    else:
        root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
