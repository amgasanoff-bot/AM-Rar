**English** | [Русский](README.ru.md)

# AM-Rar (v1.0.1)

![Platform](https://img.shields.io/badge/Platform-Linux-0078D6?style=flat-square)
![Backend](https://img.shields.io/badge/Backend-unrar%20%2F%20RAM--disk-D97706?style=flat-square)
![UI](https://img.shields.io/badge/UI-PyQt6-41CD52?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-6B7280?style=flat-square)

**AM-Rar** is a lightweight native desktop GUI utility for **Linux** designed for high-speed multi-threaded recovery of forgotten **RAR** archive passwords (RAR3 / RAR5) using custom base wordlists, combinatorial rules, and keyboard layout translation.

![AM-Rar Screenshot](screenshot.png)

## Key Features (v1.0.1)

* **High-Speed RAM Verification:**
  * Automatically copies the target archive into shared memory (`/dev/shm`) during testing to eliminate disk I/O bottlenecks.
  * Runs parallel password verification across CPU cores using `ProcessPoolExecutor` with real-time speed (`pairs/s`) and ETA calculation.
* **Flexible Phrase & Wordlist Generator:**
  * Combines base words by count (`min` to `max` words per password) with joined or space-separated formatting.
  * Supports optional word repetition, first-letter capitalization, and strict character length filtering.
* **Smart Keyboard Layout Translation:**
  * Automatically converts Cyrillic words to English (`qwerty`) keyboard layout or tests both original and translated variants separately.
* **Bilingual Native Desktop UI (EN / RU):**
  * Built with **PyQt6** for seamless integration with KDE Plasma / Wayland and other Linux desktop environments.
  * Instant one-click UI language switching (`EN / RU`) with automatic system locale detection and persistent settings.
  * Built-in dictionary editor with one-click saving to `~/AM-RAR/my_words.txt` and clipboard copy for recovered passwords.

## Download & Installation

Ready-to-install `.deb` (Ubuntu / Kubuntu / Debian) and `.rpm` (Fedora / openSUSE / ALT Linux) packages are available on the [Releases](https://https://github.com/releases) page.

* **Ubuntu / Kubuntu / Debian:**
  ```bash
  sudo apt install ./am-rar_1.0.1_all.deb
  ```
* **Fedora / openSUSE / ALT Linux:**
  ```bash
  sudo dnf install ./am-rar-1.0.1-1.noarch.rpm
  ```

## Build from Source

Install dependencies (`python3`, `python3-pyqt6`, `unrar`) and build a local `.deb` package:

```bash
git clone https://https://github.com.git
cd AM-Rar
chmod +x build_deb.sh
./build_deb.sh
sudo dpkg -i am-rar_1.0.1_all.deb
```

## Legal Disclaimer

This software is intended **solely for recovering access to your own archives** when a password has been forgotten. The author is not responsible for any misuse of this utility.
