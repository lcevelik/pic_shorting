# PicSorter — Project Tracker

## Goals

- [ ] Deliver reliable photo session sorting tool for Gaussian splatting workflows by 2026-07-01
- [ ] Support all common image formats including HEIC by 2026-07-15
- [ ] Add batch processing and CLI mode for power users by 2026-09-01

## In Progress

- [ ] Refining time-gap threshold tuning UI with live preview of session boundaries
- [ ] Testing edge cases with mixed EXIF/non-EXIF photo batches

## To Do

- [ ] Add option to move files instead of copy (to save disk space)
- [ ] Implement session preview with thumbnail grid showing first/last frame per session
- [ ] Add support for RAW formats (CR2, NEF, ARW) used in professional photography
- [ ] Create CLI mode for scripted/automated batch processing
- [ ] Add drag-and-drop support improvements for multi-folder input

## Done

- [x] EXIF DateTimeOriginal-based session detection with file modification time fallback
- [x] GUI with analyze-preview-then-sort workflow using tkinterdnd2 drag-and-drop

## Blocked



## Releases

- v0.1.0 — planned 2026-06-01 — Initial release with GUI session sorting and time-gap detection

## Notes

- Time-gap detection chosen over perceptual hashing because consecutive circling frames overlap too much in hash distance
- Supported formats: .jpg .jpeg .png .heic .tiff .tif .webp
