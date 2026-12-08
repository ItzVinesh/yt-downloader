# Max Quality YouTube Downloader

A modern desktop YouTube downloader built with Python, Tkinter, and yt-dlp.

This app downloads the best available video quality from a YouTube URL. When FFmpeg is installed, it can download the highest-quality video stream and best audio stream separately, then merge them into one MP4 file.

> This project uses Python Tkinter, so it does not use HTML/CSS. The interface is styled using Tkinter/TTK.

---

## Features

- Downloads the best available YouTube quality
- Modern dark UI
- Paste URL button
- Clear URL button
- Browse save folder
- Open save folder button
- Download progress bar
- Download speed display
- ETA display
- FFmpeg detection
- Thread-safe download handling
- Falls back to best single file if FFmpeg is not installed

---

## Requirements

- Python 3.9 or newer
- FFmpeg recommended for maximum quality
- Internet connection

---

## Recommended: Install FFmpeg

For maximum quality, FFmpeg should be installed and available in your system PATH.

### Windows

You can install FFmpeg using:
