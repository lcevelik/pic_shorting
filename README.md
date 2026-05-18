# PicSorter — Gaussian Splatting Photo Organiser

Sorts a flat folder of photos into numbered per-session subfolders, based on the **date taken** (EXIF `DateTimeOriginal`) timestamp of each image.

Built for Gaussian splatting workflows where you shoot many photos circling one object per session, then dump everything into a single folder from iCloud or a camera roll.

---

## How it works

1. Reads every image in the input folder and sorts by EXIF date taken (falls back to file modification time if EXIF is missing).
2. Walks through the sorted list: whenever the gap between two consecutive photos exceeds the **time gap threshold** (default: 30 seconds), a new session starts.
3. Copies each session into its own subfolder named `session_001_YYYY-MM-DD_HH-MM`, `session_002_…`, etc.

> **Why time-gap only, no visual similarity?**  
> Perceptual hashing was tested and removed. When circling an object, consecutive frames change enough that within-session hash distances (up to 40/64) completely overlap with between-session distances (as low as 26/64). Time gaps are the only reliable signal for this shooting style.

---

## Requirements

- Python 3.10+
- Dependencies listed in `requirements.txt`

```
pip install -r requirements.txt
```

| Package | Purpose |
|---|---|
| Pillow | EXIF reading, image loading |
| imagehash | (kept as dependency, not used in logic) |
| tkinterdnd2 | Drag-and-drop folder support in the GUI |

---

## Usage

```
python sort_pics.py
```

### GUI walkthrough

1. **Input folder** — folder containing all your unsorted photos. Supports Browse button or drag-and-drop.
2. **Output folder** — where the session subfolders will be created.
3. **Time gap threshold** — number of seconds of silence that signals a new session. Default `30`. Raise to `60`–`90` if sessions are being split too aggressively.
4. Click **Analyze** — previews the detected sessions without touching any files.
5. Review the session list, adjust threshold if needed, re-analyze.
6. Click **Sort & Copy** — copies files into session subfolders. Originals are untouched.

### Output structure

```
output_folder/
  session_001_2024-01-15_10-30/
    IMG_2890.JPEG
    IMG_2891.JPEG
    ...
  session_002_2024-01-15_10-35/
    IMG_2948.JPEG
    ...
```

---

## Supported formats

`.jpg` `.jpeg` `.png` `.heic` `.tiff` `.tif` `.webp`

---

## Tuning tips

| Situation | Fix |
|---|---|
| Too many sessions (over-splitting) | Increase time gap threshold |
| Sessions not separating | Decrease time gap threshold |
| Photos missing EXIF (screenshots, edited files) | Tool falls back to file modification time automatically |
| Shooting on multiple days | Each day's sessions are numbered sequentially; the date in the folder name keeps them distinct |
