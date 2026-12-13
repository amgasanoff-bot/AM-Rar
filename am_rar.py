#!/usr/bin/env python3
import sys
import os
import json
import time
import shutil
import locale
import itertools
import subprocess
from concurrent.futures import ProcessPoolExecutor

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGroupBox, QLineEdit, QPushButton, QPlainTextEdit, QLabel,
    QSpinBox, QCheckBox, QRadioButton, QButtonGroup, QProgressBar,
    QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QIcon

RU = "ёйцукенгшщзхъфывапролджэячсмитьбю.ЁЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ,"
EN = "`qwertyuiop[]asdfghjkl;'zxcvbnm,./~QWERTYUIOP{}ASDFGHJKL:\"ZXCVBNM<>?"
TRANS = str.maketrans(RU, EN)

RAM_ARCHIVE = "/dev/shm/rar_gui_tmp.rar"
CONFIG_PATH = os.path.expanduser("~/.config/AM-Rar/settings.json")

TRANSLATIONS = {
    "ru": {
        "window_title": "AM-Rar — Восстановление пароля RAR (Многопоточный)",
        "lang_btn": "EN",
        "lang_tooltip": "Switch interface language to English",
        "group_file": "1. Архив RAR",
        "file_placeholder": "Выберите архив RAR...",
        "btn_browse": "Выбрать...",
        "dialog_select_title": "Выберите архив RAR",
        "dialog_select_filter": "RAR архивы (*.rar);;Все файлы (*)",
        "group_words": "2. Базовые слова (по одному на строку)",
        "btn_save_words": "Сохранить словарь в ~/AM-RAR/my_words.txt",
        "status_words_saved": "Словарь сохранён в {path}\n",
        "err_save_words": "Не удалось сохранить словарь: {err}",
        "group_opts": "3. Параметры комбинаций",
        "lbl_words_from": "Слов в пароле от:",
        "lbl_to": "до:",
        "lbl_len_from": "Длина (символов) от:",
        "cb_joined": "Слитно (без пробела)",
        "cb_spaced": "Через пробел",
        "cb_cap": "+ Заглавная 1-я буква",
        "cb_repeat": "Повтор слов",
        "lbl_layout": "Раскладка:",
        "rb_orig": "Оригинал (как введено)",
        "rb_en": "Перевод в англ. раскладку (qwerty)",
        "rb_both": "Оба варианта (раздельно)",
        "btn_start": "Запустить перебор (20 потоков)",
        "btn_stop": "Остановить",
        "btn_copy": "Копировать",
        "result_placeholder": "Здесь появится найденный пароль...",
        "status_ready": "Готов к работе. Введите слова и нажмите «Запустить».\n",
        "status_generating": "Генерация списка комбинаций...\n",
        "status_cancelled": "Отменено пользователем.\n",
        "status_stopping": "Остановка процессов...\n",
        "status_error": "Ошибка: {msg}\n",
        "status_found": "ПАРОЛЬ НАЙДЕН! (можно скопировать из поля ниже):\n",
        "status_stopped": "Перебор остановлен пользователем.\n",
        "status_not_found": "Перебор завершён. Совпадений не найдено.\n",
        "status_copied": "Пароль скопирован в буфер обмена!\n",
        "status_progress": "Проверено: {done:,} / {total:,} ({pct:.1f}%) | Скорость: {speed} пар/с | Осталось: ~{eta} сек\nТекущий: {pwd}",
        "err_title": "Ошибка",
        "warn_title": "Внимание",
        "err_file_not_found": "Указанный файл архива не найден!",
        "warn_empty_list": "Список комбинаций пуст. Проверьте слова или фильтры длины.",
        "many_title": "Много вариантов",
        "many_text": "Сгенерировано {total:,} вариантов. Это займёт много времени. Продолжить?",
        "success_title": "Успех!",
        "success_text": "Пароль найден:\n\n{found}",
        "err_ram_copy": "Не удалось скопировать архив в RAM ({ram}): {err}",
    },
    "en": {
        "window_title": "AM-Rar — RAR Password Recovery (Multi-threaded)",
        "lang_btn": "RU",
        "lang_tooltip": "Переключить язык интерфейса на русский",
        "group_file": "1. RAR Archive",
        "file_placeholder": "Select a RAR archive...",
        "btn_browse": "Browse...",
        "dialog_select_title": "Select RAR Archive",
        "dialog_select_filter": "RAR archives (*.rar);;All files (*)",
        "group_words": "2. Base Words (one per line)",
        "btn_save_words": "Save dictionary to ~/AM-RAR/my_words.txt",
        "status_words_saved": "Dictionary saved to {path}\n",
        "err_save_words": "Failed to save dictionary: {err}",
        "group_opts": "3. Combination Options",
        "lbl_words_from": "Words in password from:",
        "lbl_to": "to:",
        "lbl_len_from": "Length (chars) from:",
        "cb_joined": "Joined (no space)",
        "cb_spaced": "Space-separated",
        "cb_cap": "+ Capitalize 1st letter",
        "cb_repeat": "Repeat words",
        "lbl_layout": "Layout:",
        "rb_orig": "Original (as typed)",
        "rb_en": "Convert to EN layout (qwerty)",
        "rb_both": "Both variants (separately)",
        "btn_start": "Start Recovery (20 threads)",
        "btn_stop": "Stop",
        "btn_copy": "Copy",
        "result_placeholder": "Recovered password will appear here...",
        "status_ready": "Ready. Enter base words and click Start.\n",
        "status_generating": "Generating combinations list...\n",
        "status_cancelled": "Cancelled by user.\n",
        "status_stopping": "Stopping processes...\n",
        "status_error": "Error: {msg}\n",
        "status_found": "PASSWORD FOUND! (you can copy it below):\n",
        "status_stopped": "Search stopped by user.\n",
        "status_not_found": "Search finished. No matches found.\n",
        "status_copied": "Password copied to clipboard!\n",
        "status_progress": "Checked: {done:,} / {total:,} ({pct:.1f}%) | Speed: {speed} pwd/s | ETA: ~{eta} sec\nCurrent: {pwd}",
        "err_title": "Error",
        "warn_title": "Warning",
        "err_file_not_found": "The specified archive file was not found!",
        "warn_empty_list": "Combinations list is empty. Check your words or length filters.",
        "many_title": "Too Many Variants",
        "many_text": "Generated {total:,} variants. This will take a long time. Continue?",
        "success_title": "Success!",
        "success_text": "Password found:\n\n{found}",
        "err_ram_copy": "Failed to copy archive to RAM ({ram}): {err}",
    }
}


def worker_check(pwd: str):
    res = subprocess.run(
        ["unrar", "t", f"-p{pwd}", "-y", RAM_ARCHIVE],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return pwd if res.returncode == 0 else None


class RecoveryWorker(QThread):
    progress = pyqtSignal(int, int, int, int, str)
    finished = pyqtSignal(object, bool)
    error = pyqtSignal(str)

    def __init__(self, archive: str, candidates: list[str], workers: int = 20, lang: str = "ru"):
        super().__init__()
        self.archive = archive
        self.candidates = candidates
        self.workers = workers
        self.lang = lang
        self.stop_flag = False

    def stop(self):
        self.stop_flag = True
        subprocess.run(
            ["killall", "-9", "unrar"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

    def run(self):
        total = len(self.candidates)
        try:
            shutil.copy2(self.archive, RAM_ARCHIVE)
        except Exception as e:
            msg = TRANSLATIONS[self.lang]["err_ram_copy"].format(ram=RAM_ARCHIVE, err=e)
            self.error.emit(msg)
            return

        start_t = time.time()
        found = None

        try:
            with ProcessPoolExecutor(max_workers=self.workers) as ex:
                for i, res in enumerate(ex.map(worker_check, self.candidates, chunksize=40), 1):
                    if self.stop_flag:
                        ex.shutdown(wait=False, cancel_futures=True)
                        break
                    if res:
                        found = res
                        ex.shutdown(wait=False, cancel_futures=True)
                        break
                    if i % 200 == 0 or i == total:
                        elapsed = max(time.time() - start_t, 0.01)
                        speed = int(i / elapsed)
                        eta = int((total - i) / max(speed, 1))
                        self.progress.emit(i, total, speed, eta, self.candidates[i - 1])
        finally:
            if os.path.exists(RAM_ARCHIVE):
                try:
                    os.remove(RAM_ARCHIVE)
                except OSError:
                    pass
            self.finished.emit(found, self.stop_flag)


class RarRecoveryApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.lang = self._load_language()
        self.status_key = "status_ready"
        self.status_kwargs = {}
        self.resize(690, 700)

        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "am-rar.svg")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.worker = None
        self._init_ui()
        self._apply_translations()
        self._load_default_words()

    def _load_language(self) -> str:
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if data.get("lang") in ("ru", "en"):
                        return data["lang"]
            except Exception:
                pass
        sys_lang = os.environ.get("LANG", "") or (locale.getdefaultlocale()[0] or "")
        return "ru" if sys_lang.lower().startswith("ru") else "en"

    def _save_language(self):
        try:
            os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump({"lang": self.lang}, f)
        except Exception:
            pass

    def toggle_language(self):
        self.lang = "en" if self.lang == "ru" else "ru"
        self._save_language()
        self._apply_translations()

    def _t(self, key: str, **kwargs) -> str:
        text = TRANSLATIONS[self.lang][key]
        return text.format(**kwargs) if kwargs else text

    def _set_status(self, key: str, **kwargs):
        self.status_key = key
        self.status_kwargs = kwargs
        self.status_label.setText(self._t(key, **kwargs))

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(10)

        # Верхняя панель с кнопкой переключения языка
        top_bar = QHBoxLayout()
        top_bar.addStretch()
        self.btn_lang = QPushButton()
        self.btn_lang.setFixedWidth(48)
        self.btn_lang.clicked.connect(self.toggle_language)
        top_bar.addWidget(self.btn_lang)
        main_layout.addLayout(top_bar)

        # 1. Архив RAR
        self.group_file = QGroupBox()
        layout_file = QHBoxLayout(self.group_file)

        self.file_edit = QLineEdit("")
        self.btn_browse = QPushButton()
        self.btn_browse.clicked.connect(self.browse_file)

        layout_file.addWidget(self.file_edit)
        layout_file.addWidget(self.btn_browse)
        main_layout.addWidget(self.group_file)

        # 2. Базовые слова
        self.group_words = QGroupBox()
        layout_words = QVBoxLayout(self.group_words)

        self.words_edit = QPlainTextEdit()
        self.words_edit.setFont(QFont("Monospace", 11))
        layout_words.addWidget(self.words_edit)

        words_btn_layout = QHBoxLayout()
        words_btn_layout.addStretch()
        self.btn_save_words = QPushButton()
        self.btn_save_words.clicked.connect(self.save_default_words)
        words_btn_layout.addWidget(self.btn_save_words)
        layout_words.addLayout(words_btn_layout)

        main_layout.addWidget(self.group_words, stretch=1)

        # 3. Параметры комбинаций
        self.group_opts = QGroupBox()
        layout_opts = QVBoxLayout(self.group_opts)

        row1 = QHBoxLayout()
        self.lbl_words_from = QLabel()
        row1.addWidget(self.lbl_words_from)
        self.min_words = QSpinBox()
        self.min_words.setRange(1, 8)
        self.min_words.setValue(1)
        row1.addWidget(self.min_words)

        self.lbl_words_to = QLabel()
        row1.addWidget(self.lbl_words_to)
        self.max_words = QSpinBox()
        self.max_words.setRange(1, 8)
        self.max_words.setValue(4)
        row1.addWidget(self.max_words)

        row1.addSpacing(20)
        self.lbl_len_from = QLabel()
        row1.addWidget(self.lbl_len_from)
        self.min_len = QSpinBox()
        self.min_len.setRange(1, 64)
        self.min_len.setValue(4)
        row1.addWidget(self.min_len)

        self.lbl_len_to = QLabel()
        row1.addWidget(self.lbl_len_to)
        self.max_len = QSpinBox()
        self.max_len.setRange(1, 64)
        self.max_len.setValue(25)
        row1.addWidget(self.max_len)
        row1.addStretch()
        layout_opts.addLayout(row1)

        row2 = QHBoxLayout()
        self.use_joined = QCheckBox()
        self.use_joined.setChecked(True)
        self.use_spaced = QCheckBox()
        self.use_spaced.setChecked(True)
        self.use_cap = QCheckBox()
        self.allow_repeat = QCheckBox()

        for cb in (self.use_joined, self.use_spaced, self.use_cap, self.allow_repeat):
            row2.addWidget(cb)
        row2.addStretch()
        layout_opts.addLayout(row2)

        row3 = QHBoxLayout()
        self.lbl_layout = QLabel()
        row3.addWidget(self.lbl_layout)
        self.layout_group = QButtonGroup(self)

        self.rb_orig = QRadioButton()
        self.rb_en = QRadioButton()
        self.rb_both = QRadioButton()
        self.rb_en.setChecked(True)

        for idx, rb in enumerate((self.rb_orig, self.rb_en, self.rb_both)):
            self.layout_group.addButton(rb, idx)
            row3.addWidget(rb)
        row3.addStretch()
        layout_opts.addLayout(row3)

        main_layout.addWidget(self.group_opts)

        # Управление
        ctrl_layout = QHBoxLayout()
        self.btn_start = QPushButton()
        self.btn_start.setMinimumHeight(34)
        self.btn_start.clicked.connect(self.start_search)

        self.btn_stop = QPushButton()
        self.btn_stop.setMinimumHeight(34)
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self.stop_search)

        ctrl_layout.addWidget(self.btn_start)
        ctrl_layout.addWidget(self.btn_stop)
        ctrl_layout.addStretch()
        main_layout.addLayout(ctrl_layout)

        # Прогресс и статус
        self.progress = QProgressBar()
        self.progress.setTextVisible(True)
        main_layout.addWidget(self.progress)

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        main_layout.addWidget(self.status_label)

        # Поле результата
        res_layout = QHBoxLayout()
        self.result_edit = QLineEdit()
        self.result_edit.setReadOnly(True)
        res_font = QFont("Monospace", 12)
        res_font.setBold(True)
        self.result_edit.setFont(res_font)

        self.btn_copy = QPushButton()
        self.btn_copy.setEnabled(False)
        self.btn_copy.clicked.connect(self.copy_result)

        res_layout.addWidget(self.result_edit)
        res_layout.addWidget(self.btn_copy)
        main_layout.addLayout(res_layout)

    def _apply_translations(self):
        self.setWindowTitle(self._t("window_title"))
        self.btn_lang.setText(self._t("lang_btn"))
        self.btn_lang.setToolTip(self._t("lang_tooltip"))

        self.group_file.setTitle(self._t("group_file"))
        self.file_edit.setPlaceholderText(self._t("file_placeholder"))
        self.btn_browse.setText(self._t("btn_browse"))

        self.group_words.setTitle(self._t("group_words"))
        self.btn_save_words.setText(self._t("btn_save_words"))

        self.group_opts.setTitle(self._t("group_opts"))
        self.lbl_words_from.setText(self._t("lbl_words_from"))
        self.lbl_words_to.setText(self._t("lbl_to"))
        self.lbl_len_from.setText(self._t("lbl_len_from"))
        self.lbl_len_to.setText(self._t("lbl_to"))

        self.use_joined.setText(self._t("cb_joined"))
        self.use_spaced.setText(self._t("cb_spaced"))
        self.use_cap.setText(self._t("cb_cap"))
        self.allow_repeat.setText(self._t("cb_repeat"))

        self.lbl_layout.setText(self._t("lbl_layout"))
        self.rb_orig.setText(self._t("rb_orig"))
        self.rb_en.setText(self._t("rb_en"))
        self.rb_both.setText(self._t("rb_both"))

        self.btn_start.setText(self._t("btn_start"))
        self.btn_stop.setText(self._t("btn_stop"))
        self.btn_copy.setText(self._t("btn_copy"))
        self.result_edit.setPlaceholderText(self._t("result_placeholder"))

        self.status_label.setText(self._t(self.status_key, **self.status_kwargs))

    def _load_default_words(self):
        words_path = os.path.expanduser("~/AM-RAR/my_words.txt")
        if os.path.exists(words_path):
            with open(words_path, "r", encoding="utf-8") as f:
                self.words_edit.setPlainText(f.read())

    def save_default_words(self):
        words_dir = os.path.expanduser("~/AM-RAR")
        os.makedirs(words_dir, exist_ok=True)
        words_path = os.path.join(words_dir, "my_words.txt")
        try:
            with open(words_path, "w", encoding="utf-8") as f:
                f.write(self.words_edit.toPlainText())
            self._set_status("status_words_saved", path=words_path)
        except Exception as e:
            QMessageBox.critical(self, self._t("err_title"), self._t("err_save_words", err=e))

    def browse_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            self._t("dialog_select_title"),
            "",
            self._t("dialog_select_filter")
        )
        if path:
            self.file_edit.setText(path)

    def build_candidates(self) -> list[str]:
        raw = [line.strip() for line in self.words_edit.toPlainText().splitlines() if line.strip()]
        raw = list(dict.fromkeys(raw))
        if not raw:
            return []

        en_list = list(dict.fromkeys(w.translate(TRANS) for w in raw))
        mode_id = self.layout_group.checkedId()

        groups = []
        if mode_id in (0, 2):
            groups.append(raw)
        if mode_id in (1, 2) and (en_list != raw or mode_id == 1):
            groups.append(en_list)

        seps = []
        if self.use_joined.isChecked():
            seps.append("")
        if self.use_spaced.isChecked():
            seps.append(" ")
        if not seps:
            seps = [""]

        w_min, w_max = self.min_words.value(), self.max_words.value()
        l_min, l_max = self.min_len.value(), self.max_len.value()
        do_cap = self.use_cap.isChecked()
        do_rep = self.allow_repeat.isChecked()

        seen = set()
        cands = []
        for grp in groups:
            for length in range(w_min, w_max + 1):
                gen = itertools.product(grp, repeat=length) if do_rep else itertools.permutations(grp, length)
                for combo in gen:
                    for sep in seps:
                        if length == 1 and sep == " ":
                            continue
                        pwd = sep.join(combo)
                        if l_min <= len(pwd) <= l_max:
                            variants = (pwd, pwd[:1].upper() + pwd[1:]) if do_cap else (pwd,)
                            for v in variants:
                                if v not in seen:
                                    seen.add(v)
                                    cands.append(v)
        return cands

    def start_search(self):
        archive = self.file_edit.text().strip()
        if not os.path.exists(archive):
            QMessageBox.critical(self, self._t("err_title"), self._t("err_file_not_found"))
            return

        self._set_status("status_generating")
        QApplication.processEvents()

        candidates = self.build_candidates()
        total = len(candidates)

        if total == 0:
            QMessageBox.warning(self, self._t("warn_title"), self._t("warn_empty_list"))
            self._set_status("status_ready")
            return

        if total > 2_000_000:
            reply = QMessageBox.question(
                self,
                self._t("many_title"),
                self._t("many_text", total=total),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                self._set_status("status_cancelled")
                return

        self._set_controls_running(True)
        self.progress.setMaximum(total)
        self.progress.setValue(0)
        self.result_edit.clear()
        self.btn_copy.setEnabled(False)

        self.worker = RecoveryWorker(archive, candidates, workers=20, lang=self.lang)
        self.worker.progress.connect(self.update_ui)
        self.worker.finished.connect(self.finish_ui)
        self.worker.error.connect(self.on_worker_error)
        self.worker.start()

    def update_ui(self, done: int, total: int, speed: int, eta: int, current_pwd: str):
        self.progress.setValue(done)
        pct = done * 100 / total
        self._set_status("status_progress", done=done, total=total, pct=pct, speed=speed, eta=eta, pwd=current_pwd)

    def stop_search(self):
        if self.worker and self.worker.isRunning():
            self._set_status("status_stopping")
            self.btn_stop.setEnabled(False)
            self.worker.stop()

    def on_worker_error(self, msg: str):
        self._set_controls_running(False)
        self._set_status("status_error", msg=msg)
        QMessageBox.critical(self, self._t("err_title"), msg)

    def finish_ui(self, found, was_stopped: bool):
        self._set_controls_running(False)
        if found:
            self.progress.setValue(self.progress.maximum())
            self._set_status("status_found")
            self.result_edit.setText(found)
            self.btn_copy.setEnabled(True)
            QMessageBox.information(self, self._t("success_title"), self._t("success_text", found=found))
        elif was_stopped:
            self._set_status("status_stopped")
        else:
            self._set_status("status_not_found")

    def copy_result(self):
        text = self.result_edit.text()
        if text:
            QApplication.clipboard().setText(text)
            self._set_status("status_copied")

    def _set_controls_running(self, running: bool):
        self.btn_start.setEnabled(not running)
        self.btn_browse.setEnabled(not running)
        self.file_edit.setEnabled(not running)
        self.words_edit.setEnabled(not running)
        self.btn_save_words.setEnabled(not running)
        self.btn_stop.setEnabled(running)

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait(1000)
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setDesktopFileName("am-rar")
    window = RarRecoveryApp()
    window.show()
    sys.exit(app.exec())
