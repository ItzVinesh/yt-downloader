# Max Quality YouTube Downloader

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![UI](https://img.shields.io/badge/UI-Tkinter-orange)
![yt-dlp](https://img.shields.io/badge/yt--dlp-latest-green)
![FFmpeg](https://img.shields.io/badge/FFmpeg-Recommended-red)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

A modern desktop YouTube downloader built with **Python**, **Tkinter**, **yt-dlp**, and **FFmpeg**.

This app downloads the best available video quality from YouTube. When FFmpeg is installed, it downloads the highest-quality separate video stream and best audio stream, then merges them into a single MP4 file.

It supports:

- Normal public YouTube videos
- Members-Only videos using cookies
- Age-Restricted videos using cookies

> This project is a desktop application built with Tkinter, so it does not use HTML/CSS. The interface is styled using Tkinter/TTK.

---

## Features

- Downloads the best available YouTube quality
- Supports up to 1080p, 1440p, 2160p / 4K, and higher if available
- Modern dark-themed UI
- Paste URL button
- Clear URL button
- Browse save folder
- Open save folder button
- Cookies file support for restricted videos
- Real-time download progress
- Download speed display
- ETA display
- FFmpeg detection
- Thread-safe download handling
- Falls back to best single file if FFmpeg is not installed

---

## Screenshot

<!-- Add a screenshot later if you want -->
<!-- Example:
![App Screenshot](docs/screenshot.png)
-->

---

## Requirements

- Python 3.9 or newer
- pip
- FFmpeg recommended for maximum quality
- Internet connection

---

## Recommended: Install FFmpeg

FFmpeg is required for downloading and merging the highest-quality separate video and audio streams.

Without FFmpeg, the app may fall back to a lower-quality combined stream.

### Windows

Install FFmpeg using:

```bash
winget install Gyan.FFmpeg