# AM-Rar

[Русская версия (Russian)](README.ru.md)

A **PyQt6** graphical utility for multi-threaded recovery of forgotten passwords for **RAR** archives (RAR3 / RAR5) on Linux using a custom base wordlist and combinatorial rules.

![AM-Rar Screenshot](screenshot.png)

## Features
* **High-speed verification:** Copies the archive into RAM (`/dev/shm`) during testing and runs multi-process checks via `ProcessPoolExecutor`.
* **Flexible phrase generator:** Combines words by count (joined or space-separated, with optional word repetition, capitalization, and length filtering).
* **Keyboard layout translation:** Automatically converts Cyrillic words to English (`qwerty`) layout or tests both variants separately.
* **User-friendly workflow:** Saves your personal dictionary directly to `~/AM-RAR/my_words.txt`, displays real-time speed and ETA, and copies the recovered password in one click.
* **Native Linux integration:** Built for KDE Plasma / Wayland with a ready-to-use `.deb` package builder.

## Requirements
* **OS:** Ubuntu / Kubuntu / Debian (Linux)
* **Dependencies:** `python3`, `python3-pyqt6`, `unrar`

Install dependencies on Ubuntu / Kubuntu:
```bash
sudo apt update && sudo apt install -y python3 python3-pyqt6 unrar
```

## Download
Ready-to-install `.deb` (Ubuntu / Kubuntu / Debian) and `.rpm` (Fedora / openSUSE / ALT Linux) packages are available on the [Releases](https://github.com) page.

* **Ubuntu / Kubuntu / Debian:**
  ```bash
  sudo apt install ./am-rar_1.0.0_all.deb
  ```
* **Fedora / openSUSE / ALT Linux:**
  ```bash
  sudo dnf install ./am-rar-1.0.0-1.noarch.rpm
  ```

## Build & Installation (.deb)
```bash
git clone https://github.comamgasanoff-bot/AM-Rar.git
cd AM-Rar
chmod +x build_deb.sh
./build_deb.sh
sudo dpkg -i am-rar_1.0.0_all.deb
```

Once installed, launch **AM-Rar** from your application menu (**Utilities**) or run `am-rar` in the terminal. To run directly without installation, use `python3 am_rar.py`.

## Legal Disclaimer
This software is intended **solely for recovering access to your own archives** when a password has been forgotten. The author is not responsible for any misuse of this utility.
