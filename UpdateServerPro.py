# === ЧАСТЬ 1 из 31: FTP & HTTP Update Server Pro v1.4.7 (Импорты и константы лимитов лога) ===
import calendar
import configparser
import ftplib
import http.server
import os
import shutil
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime
import customtkinter as ctk
import pystray
import schedule
from PIL import Image, ImageDraw

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

APP_NAME = "FTP & HTTP Update Server Pro"
APP_VERSION = "1.4.7 Pro"
APP_DATE = "23.12.2026"
CONFIG_FILE = "server_config.ini"
ICON_FILE = "icon_R_bright.ico"
CLIENTS_LOG_FILE = "clients_log.txt"
LOG_WARN_BYTES = 5 * 1024 * 1024
LOG_MAX_BYTES = 10 * 1024 * 1024

# === ЧАСТЬ 2 из 31: FTP & HTTP Update Server Pro v1.4.7 (Многопоточный HTTP и начало словаря RU) ===
def get_resource_path(rel_path):
    return os.path.join(getattr(sys, "_MEIPASS", os.path.abspath(".")), rel_path)

class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True

LANGS = {
    "RU": {
        "title": f"{APP_NAME} v1.4.7",
        "http_off": "● HTTP Сервер: ОСТАНОВЛЕН",
        "http_on": "● HTTP Сервер: РАБОТАЕТ",
        "ftp_wait": "● FTP: Ожидание",
        "ftp_run": "● FTP: Скачивание...",
        "cli_idle": "● Клиенты: нет активных",
        "cli_last": "● Клиент:",
        "btn_start": "Запустить HTTP",
        "btn_stop": "Остановить HTTP",
        "btn_sync": "Скачать сейчас",
        "btn_ftp_stop": "Остановить FTP",
        "btn_clients": "Клиенты",
        "btn_tray": "В трей",
        "btn_about": "О программе",
        "btn_help": "Инструкция",
        "tab_ftp": "Настройки FTP",
        "tab_http": "Локальный сервер и Сеть",
        "tab_sched": "Расписание и Система",
        "save_btn": "Сохранить все настройки",

# === ЧАСТЬ 3 из 31: FTP & HTTP Update Server Pro v1.4.7 (Продолжение RU: уведомления в трее и О программе) ===
        "lbl_mirror": "Режим зеркала (удалять устаревшие локальные файлы)",
        "lbl_bind_ip": "IP прослушивания (подсеть):",
        "lbl_net_btn": "Записать в Hosts + Открыть порт Firewall",
        "lbl_sched_on": "Включить автосинхронизацию по расписанию",
        "lbl_daily": "Время запуска (08:00, 14:00):",
        "lbl_auto_http": "Автозапуск HTTP-сервера при старте",
        "lbl_interval": "Или интервал (мин, 0=выкл):",
        "tray_open": "Открыть окно",
        "tray_settings": "Настройки",
        "tray_test": "Тест сервера",
        "tray_notify": "Уведомления в трее",
        "cli_win_title": f"Монитор клиентских подключений — {APP_NAME}",
        "cli_hdr": "ПК в локальной сети, скачивающие обновления:",
        "cli_col_hdr": "IP-адрес ПК        | Время    | Файлов | Объём (МБ) | Последний скачанный файл",
        "cli_empty": "Пока ни один клиентский ПК не подключался за текущую сессию.",
        "cli_clear": "Очистить список",
        "cli_open_log": "Открыть лог",
        "cli_del_log": "Удалить файл лога",
        "cli_log_sz": "Размер файла лога:",
        "cli_log_warn": "ВНИМАНИЕ: Размер clients_log.txt превысил 5 МБ! Рекомендуется очистить лог (автоочистка сработает при 10 МБ).",
        "cli_log_auto": "АВТООЧИСТКА: Файл clients_log.txt превысил 10 МБ и был автоматически очищен.",
        "cli_log_cleared": "Файл clients_log.txt очищен пользователем.",
        "cli_notify_title": "Клиент подключился к обновлениям",
        "cli_notify_body": "ПК с IP {ip} начал скачивание ({file})",
        "help_title": f"Руководство пользователя — {APP_NAME}",
        "about_sub": "Локальный сервер синхронизации и раздачи обновлений",
        "dev_lbl": "Разработчик проекта:",
        "dev_name": "Попов Ринат Рашитович",
        "dev_pos": "Главный специалист по информационным технологиям\nСырдарьинский областной филиал\nОтдел службы поддержки",

# === ЧАСТЬ 4 из 31: FTP & HTTP Update Server Pro v1.4.7 (Завершение RU и начало UZ) ===
        "tech_lbl": "Техническая информация:",
        "tech_txt": "Программа разработана на языке Python 3.14 с использованием библиотек CustomTkinter, ftplib, ThreadingHTTPServer, schedule и pystray для инкрементальной синхронизации (размер + дата MDTM), учёта клиентов по IP с авторотацией логов и управления из трея.",
        "purp_lbl": "Назначение:",
        "purp_txt": "Автоматическая загрузка обновлений с головного FTP-сервера (порт 21) по расписанию и их высокоскоростная локальная HTTP-раздача (порт 80) клиентским ПК с безопасным протоколированием подключений.",
        "close_btn": "OK / Закрыть"
    },
    "UZ": {
        "title": f"{APP_NAME} v1.4.7",
        "http_off": "● HTTP Server: TO'XTATILGAN",
        "http_on": "● HTTP Server: ISHLAMOQDA",
        "ftp_wait": "● FTP: Kutilmoqda",
        "ftp_run": "● FTP: Yuklanmoqda...",
        "cli_idle": "● Mijozlar: faol ulanish yo'q",
        "cli_last": "● Mijoz:",
        "btn_start": "HTTP ni yoqish",
        "btn_stop": "HTTP ni to'xtatish",
        "btn_sync": "Hozir yuklash",
        "btn_ftp_stop": "FTP ni to'xtatish",
        "btn_clients": "Mijozlar",
        "btn_tray": "Treyga",
        "btn_about": "Dastur haqida",
        "btn_help": "Yo'riqnoma",
        "tab_ftp": "FTP sozlamalari",
        "tab_http": "Mahalliy server va Tarmoq",
        "tab_sched": "Jadval va Tizim",
        "save_btn": "Barcha sozlamalarni saqlash",

# === ЧАСТЬ 5 из 31: FTP & HTTP Update Server Pro v1.4.7 (Продолжение UZ с пунктом уведомлений) ===
        "lbl_mirror": "Ko'zgu rejimi (eskirgan mahalliy fayllarni o'chirish)",
        "lbl_bind_ip": "Tinglash IP-manzili (tarmoq):",
        "lbl_net_btn": "Hosts ga yozish + Firewall portini ochish",
        "lbl_sched_on": "Jadval bo'yicha avtosinxronlashni yoqish",
        "lbl_daily": "Ishga tushish vaqti (08:00, 14:00):",
        "lbl_auto_http": "Dastur ochilganda HTTP serverni yoqish",
        "lbl_interval": "Yoki interval (daq, 0=o'chiq):",
        "tray_open": "Oynani ochish",
        "tray_settings": "Sozlamalar",
        "tray_test": "Server testi",
        "tray_notify": "Treydagi bildirishnomalar",
        "cli_win_title": f"Mijoz ulanishlari monitori — {APP_NAME}",
        "cli_hdr": "Yangilanishlarni yuklab olayotgan tarmoq kompyuterlari:",
        "cli_col_hdr": "Kompyuter IP       | Vaqt     | Fayl   | Hajm (MB)  | Oxirgi yuklangan fayl",
        "cli_empty": "Joriy seansda hali birorta ham mijoz kompyuteri ulanmagan.",
        "cli_clear": "Ro'yxatni tozalash",
        "cli_open_log": "Logni ochish",
        "cli_del_log": "Log faylini o'chirish",
        "cli_log_sz": "Log fayli hajmi:",
        "cli_log_warn": "DIQQAT: clients_log.txt hajmi 5 MB dan oshdi! Logni tozalash tavsiya etiladi (10 MB da avtomatik tozalanadi).",
        "cli_log_auto": "AVTOTOZALASH: clients_log.txt hajmi 10 MB dan oshdi va avtomatik tozalandi.",
        "cli_log_cleared": "clients_log.txt fayli foydalanuvchi tomonidan tozalandi.",
        "cli_notify_title": "Mijoz yangilanishga ulandi",
        "cli_notify_body": "{ip} IP-manzilli kompyuter yuklashni boshladi ({file})",
        "help_title": f"Foydalanuvchi qo'llanmasi — {APP_NAME}",
        "about_sub": "Yangilanishlarni sinxronlash va tarqatish serveri",

# === ЧАСТЬ 6 из 31: FTP & HTTP Update Server Pro v1.4.7 (Завершение UZ и начало EN) ===
        "dev_lbl": "Loyiha ishlab chiquvchisi:",
        "dev_name": "Popov Rinat Rashitovich",
        "dev_pos": "Axborot texnologiyalari bo'yicha bosh mutaxassis\nSirdaryo viloyati filiali\nQo'llab-quvvatlash xizmati bo'limi",
        "tech_lbl": "Texnik ma'lumot:",
        "tech_txt": "Dastur Python 3.14 tilida CustomTkinter, ftplib, ThreadingHTTPServer, schedule va pystray kutubxonalari asosida fayllarni hajmi va sanasi (MDTM) bo'yicha sinxronlash, mijozlarni IP bo'yicha hisobga olish va loglarni avtotozalash uchun yaratilgan.",
        "purp_lbl": "Maqsadi:",
        "purp_txt": "Bosh FTP-serverdan (21-port) yangilanishlarni jadval asosida avtomatik yuklab olish va filial tarmog'idagi mijoz kompyuterlariga HTTP (80-port) orqali xavfsiz qayd etgan holda tarqatish.",
        "close_btn": "OK / Yopish"
    },
    "EN": {
        "title": f"{APP_NAME} v1.4.7",
        "http_off": "● HTTP Server: STOPPED",
        "http_on": "● HTTP Server: RUNNING",
        "ftp_wait": "● FTP: Idle",
        "ftp_run": "● FTP: Syncing...",
        "cli_idle": "● Clients: no active sessions",
        "cli_last": "● Client:",
        "btn_start": "Start HTTP",
        "btn_stop": "Stop HTTP",
        "btn_sync": "Sync Now",
        "btn_ftp_stop": "Stop FTP",
        "btn_clients": "Clients",
        "btn_tray": "To Tray",
        "btn_about": "About",
        "btn_help": "Manual",
        "tab_ftp": "FTP Settings",

# === ЧАСТЬ 7 из 31: FTP & HTTP Update Server Pro v1.4.7 (Продолжение EN с пунктом уведомлений) ===
        "tab_http": "Local Server & Network",
        "tab_sched": "Schedule & System",
        "save_btn": "Save All Settings",
        "lbl_mirror": "Mirror mode (Delete obsolete local files)",
        "lbl_bind_ip": "Bind IP (Subnet):",
        "lbl_net_btn": "Write Hosts + Open Firewall Port",
        "lbl_sched_on": "Enable Auto-Sync Scheduler",
        "lbl_daily": "Daily Times (08:00, 14:00):",
        "lbl_auto_http": "Auto-start HTTP server on launch",
        "lbl_interval": "Or Interval (min, 0=off):",
        "tray_open": "Open Window",
        "tray_settings": "Settings",
        "tray_test": "Test Server",
        "tray_notify": "Tray Notifications",
        "cli_win_title": f"Client Connections Monitor — {APP_NAME}",
        "cli_hdr": "LAN workstations downloading updates:",
        "cli_col_hdr": "Client IP          | Time     | Files  | Size (MB)  | Last Downloaded File",
        "cli_empty": "No client workstations have connected during this session yet.",
        "cli_clear": "Clear List",
        "cli_open_log": "Open Log",
        "cli_del_log": "Delete Log File",
        "cli_log_sz": "Log file size:",
        "cli_log_warn": "WARNING: clients_log.txt exceeded 5 MB! Please clear the log (auto-clears at 10 MB).",
        "cli_log_auto": "AUTO-CLEAN: clients_log.txt exceeded 10 MB and was automatically cleared.",
        "cli_log_cleared": "clients_log.txt was cleared by user.",
        "cli_notify_title": "Client Connected for Updates",
        "cli_notify_body": "PC {ip} started downloading ({file})",

# === ЧАСТЬ 8 из 31: FTP & HTTP Update Server Pro v1.4.7 (Завершение EN, генерация флажков и иконки) ===
        "help_title": f"User Manual — {APP_NAME}",
        "about_sub": "Local Update Synchronization & Distribution Server",
        "dev_lbl": "Project Developer:",
        "dev_name": "Popov Rinat Rashitovich",
        "dev_pos": "Chief Specialist in Information Technology\nSyrdarya Regional Branch\nSupport Service Department",
        "tech_lbl": "Technical Information:",
        "tech_txt": "Built with Python 3.14 using CustomTkinter, ftplib, ThreadingHTTPServer, schedule, and pystray for incremental sync (size & MDTM timestamp), IP client tracking with log auto-rotation, and tray control.",
        "purp_lbl": "Purpose:",
        "purp_txt": "Scheduled downloading of updates from the main FTP server (port 21) and high-speed local HTTP distribution (port 80) to branch workstations with safe IP access logging.",
        "close_btn": "OK / Close"
    }
}

def create_flag_icon(is_running=False):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    fill_c = "#28a745" if is_running else "#dc3545"
    edge_c = "#50fa7b" if is_running else "#ff5555"
    draw.rounded_rectangle([10, 6, 16, 58], radius=3, fill="#e6e6e6")
    draw.ellipse([8, 4, 18, 12], fill="#ffd700")
    draw.polygon([(16, 10), (36, 6), (56, 12), (56, 36), (36, 30), (16, 34)], fill=fill_c, outline=edge_c)
    return img

def ensure_icon():
    ico_path = get_resource_path(ICON_FILE)
    if os.path.exists(ico_path): return Image.open(ico_path), ico_path
    img = create_flag_icon(False)
    img.save(ICON_FILE, format="ICO")
    return img, ICON_FILE

# === ЧАСТЬ 9 из 31: FTP & HTTP Update Server Pro v1.4.7 (Класс приложения и загрузка конфига) ===
class UpdateServerProApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.icon_red, self.icon_green = create_flag_icon(False), create_flag_icon(True)
        _, self.ico_path = ensure_icon()
        if os.path.exists(self.ico_path): self.iconbitmap(self.ico_path)
        self.http_server, self.is_syncing, self.stop_ftp_flag, self.tray_icon = None, False, False, None
        self.client_stats, self.client_notify_ts, self.clients_win = {}, {}, None
        self.log_warn_shown, self.log_lock = False, threading.Lock()
        self.load_or_create_config()
        self.notify_enabled = self.config.getboolean("APP", "tray_notify", fallback=True)
        self.cur_lang = self.config["APP"].get("lang", "RU")
        self.title(LANGS[self.cur_lang]["title"])
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.quit_app)
        self.build_ui()
        self.after(20, lambda: self.center_window(self, 960, 640))
        self.start_scheduler_loop()
        if self.config.getboolean("APP", "autostart_http", fallback=True):
            self.after(500, self.start_http_server)

    def load_or_create_config(self):
        self.config = configparser.ConfigParser()
        if not os.path.exists(CONFIG_FILE):
            self.config["APP"] = {"lang": "RU", "autostart_http": "True", "tray_notify": "True"}
            self.config["FTP"] = {"host": "192.168.7.48", "port": "21", "user": "ftp", "password": "ftp", "remote_dir": "/", "local_dir": r"d:\OPEN\domain\esd", "delete_obsolete": "False"}
            self.config["HTTP"] = {"bind_ip": "0.0.0.0", "port": "80", "domain_alias": "cbsupdate.turonbank.uz"}
            self.config["SCHEDULE"] = {"enabled": "True", "interval_minutes": "0", "daily_time": "08:00"}
            with open(CONFIG_FILE, "w", encoding="utf-8") as f: self.config.write(f)
        else:
            self.config.read(CONFIG_FILE, encoding="utf-8")
            if "APP" not in self.config: self.config["APP"] = {"lang": "RU", "autostart_http": "True", "tray_notify": "True"}

# === ЧАСТЬ 10 из 31: FTP & HTTP Update Server Pro v1.4.7 (Трей, центрирование, перевод и сохранение IP) ===
    def update_tray_state(self):
        if self.tray_icon:
            self.tray_icon.icon = self.icon_green if self.http_server else self.icon_red
            self.tray_icon.update_menu()

    def center_window(self, win, w, h, parent=None):
        if parent is not None:
            x = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
            y = parent.winfo_rooty() + (parent.winfo_height() - h) // 2
        else:
            x = (self.winfo_screenwidth() - w) // 2
            y = (self.winfo_screenheight() - h) // 2
        win.geometry(f"{w}x{h}+{max(0, x)}+{max(0, y)}")

    def tr(self, key):
        return LANGS.get(self.cur_lang, LANGS["RU"]).get(key, key)

    def get_local_ips(self):
        ips = ["0.0.0.0", "127.0.0.1"]
        try:
            for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
                if ip not in ips: ips.append(ip)
        except Exception: pass
        return ips

# === ЧАСТЬ 11 из 31: FTP & HTTP Update Server Pro v1.4.7 (Сохранение настроек и смена языка) ===
    def save_config(self):
        self.config["APP"]["lang"] = self.cur_lang
        self.config["APP"]["autostart_http"] = str(self.auto_http_var.get())
        self.config["APP"]["tray_notify"] = str(self.notify_enabled)
        self.config["FTP"]["host"] = self.ftp_host_entry.get().strip()
        self.config["FTP"]["port"] = self.ftp_port_entry.get().strip()
        self.config["FTP"]["user"] = self.ftp_user_entry.get().strip()
        self.config["FTP"]["password"] = self.ftp_pass_entry.get().strip()
        self.config["FTP"]["remote_dir"] = self.ftp_remote_entry.get().strip()
        self.config["FTP"]["local_dir"] = self.local_dir_entry.get().strip()
        self.config["FTP"]["delete_obsolete"] = str(self.delete_var.get())
        self.config["HTTP"]["bind_ip"] = self.http_ip_combo.get().strip()
        self.config["HTTP"]["port"] = self.http_port_entry.get().strip()
        self.config["HTTP"]["domain_alias"] = self.domain_entry.get().strip()
        self.config["SCHEDULE"]["enabled"] = str(self.sched_var.get())
        self.config["SCHEDULE"]["interval_minutes"] = self.interval_entry.get().strip()
        self.config["SCHEDULE"]["daily_time"] = self.daily_time_entry.get().strip()
        with open(CONFIG_FILE, "w", encoding="utf-8") as f: self.config.write(f)
        self.log("Настройки сохранены / Sozlamalar saqlandi / Settings saved.")
        self.setup_schedule_jobs()

    def change_language(self, choice):
        self.cur_lang = choice
        self.config["APP"]["lang"] = choice
        with open(CONFIG_FILE, "w", encoding="utf-8") as f: self.config.write(f)
        for widget in self.winfo_children(): widget.destroy()
        self.title(self.tr("title"))
        self.build_ui()
        self.update_tray_state()

# === ЧАСТЬ 12 из 31: FTP & HTTP Update Server Pro v1.4.7 (Верхняя панель кнопок интерфейса) ===
    def build_ui(self):
        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=12, pady=8)

        self.btn_toggle_http = ctk.CTkButton(top, text=self.tr("btn_start"), width=135, fg_color="#28a745", hover_color="#218838", command=self.toggle_http_server)
        self.btn_toggle_http.pack(side="left", padx=4, pady=8)

        self.btn_sync_now = ctk.CTkButton(top, text=self.tr("btn_sync"), width=125, command=self.trigger_manual_sync)
        self.btn_sync_now.pack(side="left", padx=4)

        self.btn_clients = ctk.CTkButton(top, text=f"💻 {self.tr('btn_clients')} ({len(self.client_stats)})", width=125, fg_color="#008080", hover_color="#006666", command=self.show_clients_window)
        self.btn_clients.pack(side="left", padx=4)

        self.btn_tray = ctk.CTkButton(top, text=self.tr("btn_tray"), width=80, fg_color="#44475a", hover_color="#6272a4", command=self.hide_to_tray)
        self.btn_tray.pack(side="left", padx=4)

        self.btn_about = ctk.CTkButton(top, text=f"i  {self.tr('btn_about')}", width=115, fg_color="#1f6aa5", command=self.show_about_window)
        self.btn_about.pack(side="left", padx=4)

        self.btn_help = ctk.CTkButton(top, text=f"?  {self.tr('btn_help')}", width=110, fg_color="#2b579a", command=self.show_help_window)
        self.btn_help.pack(side="left", padx=4)

        self.lang_menu = ctk.CTkOptionMenu(top, values=["RU", "UZ", "EN"], width=68, command=self.change_language)
        self.lang_menu.set(self.cur_lang); self.lang_menu.pack(side="right", padx=5)

# === ЧАСТЬ 13 из 31: FTP & HTTP Update Server Pro v1.4.7 (Статус-панель и вкладка Настройки FTP) ===
        stat = ctk.CTkFrame(self, fg_color="transparent")
        stat.pack(fill="x", padx=15, pady=2)
        is_run = self.http_server is not None
        self.http_status_lbl = ctk.CTkLabel(stat, text=self.tr("http_on") if is_run else self.tr("http_off"), text_color="#50fa7b" if is_run else "#ff5555", font=("Segoe UI", 12, "bold"))
        self.http_status_lbl.pack(side="left", padx=4)
        self.cli_status_lbl = ctk.CTkLabel(stat, text=self.tr("cli_idle"), text_color="#8be9fd", font=("Segoe UI", 12))
        self.cli_status_lbl.pack(side="left", padx=18)
        self.ftp_status_lbl = ctk.CTkLabel(stat, text=self.tr("ftp_wait"), text_color="#aaaaaa", font=("Segoe UI", 12))
        self.ftp_status_lbl.pack(side="right", padx=4)
        if is_run:
            self.btn_toggle_http.configure(text=self.tr("btn_stop"), fg_color="#dc3545", hover_color="#c82333")

        self.progress = ctk.CTkProgressBar(self, height=10)
        self.progress.pack(fill="x", padx=15, pady=4); self.progress.set(0)

        self.tabs = ctk.CTkTabview(self, height=230)
        self.tabs.pack(fill="x", padx=12, pady=4)
        t_ftp, t_http, t_sys = self.tabs.add(self.tr("tab_ftp")), self.tabs.add(self.tr("tab_http")), self.tabs.add(self.tr("tab_sched"))

        ctk.CTkLabel(t_ftp, text="FTP Host:").grid(row=0, column=0, padx=10, pady=6, sticky="w")
        self.ftp_host_entry = ctk.CTkEntry(t_ftp, width=180); self.ftp_host_entry.insert(0, self.config["FTP"]["host"]); self.ftp_host_entry.grid(row=0, column=1, padx=10, pady=6)
        ctk.CTkLabel(t_ftp, text="Port:").grid(row=0, column=2, padx=10, pady=6, sticky="w")
        self.ftp_port_entry = ctk.CTkEntry(t_ftp, width=80); self.ftp_port_entry.insert(0, self.config["FTP"]["port"]); self.ftp_port_entry.grid(row=0, column=3, padx=10, pady=6, sticky="w")
        ctk.CTkLabel(t_ftp, text="User / Login:").grid(row=1, column=0, padx=10, pady=6, sticky="w")
        self.ftp_user_entry = ctk.CTkEntry(t_ftp, width=180); self.ftp_user_entry.insert(0, self.config["FTP"]["user"]); self.ftp_user_entry.grid(row=1, column=1, padx=10, pady=6)
        ctk.CTkLabel(t_ftp, text="Password:").grid(row=1, column=2, padx=10, pady=6, sticky="w")
        self.ftp_pass_entry = ctk.CTkEntry(t_ftp, width=180, show="*"); self.ftp_pass_entry.insert(0, self.config["FTP"]["password"]); self.ftp_pass_entry.grid(row=1, column=3, padx=10, pady=6)

# === ЧАСТЬ 14 из 31: FTP & HTTP Update Server Pro v1.4.7 (Окончание вкладки FTP и вкладка HTTP) ===
        ctk.CTkLabel(t_ftp, text="FTP Dir:").grid(row=2, column=0, padx=10, pady=6, sticky="w")
        self.ftp_remote_entry = ctk.CTkEntry(t_ftp, width=180)
        self.ftp_remote_entry.insert(0, self.config["FTP"]["remote_dir"])
        self.ftp_remote_entry.grid(row=2, column=1, padx=10, pady=6)

        ctk.CTkLabel(t_ftp, text="Local Dir:").grid(row=2, column=2, padx=10, pady=6, sticky="w")
        self.local_dir_entry = ctk.CTkEntry(t_ftp, width=220)
        self.local_dir_entry.insert(0, self.config["FTP"]["local_dir"])
        self.local_dir_entry.grid(row=2, column=3, padx=10, pady=6)

        self.delete_var = ctk.BooleanVar(value=self.config.getboolean("FTP", "delete_obsolete", fallback=False))
        ctk.CTkCheckBox(t_ftp, text=self.tr("lbl_mirror"), variable=self.delete_var).grid(row=3, column=0, columnspan=4, padx=10, pady=6, sticky="w")

        ctk.CTkLabel(t_http, text=self.tr("lbl_bind_ip")).grid(row=0, column=0, padx=10, pady=8, sticky="w")
        self.http_ip_combo = ctk.CTkComboBox(t_http, values=self.get_local_ips(), width=180)
        self.http_ip_combo.set(self.config["HTTP"]["bind_ip"])
        self.http_ip_combo.grid(row=0, column=1, padx=10, pady=8)

        ctk.CTkLabel(t_http, text="HTTP Port:").grid(row=0, column=2, padx=10, pady=8, sticky="w")
        self.http_port_entry = ctk.CTkEntry(t_http, width=80)
        self.http_port_entry.insert(0, self.config["HTTP"]["port"])
        self.http_port_entry.grid(row=0, column=3, padx=10, pady=8)

        ctk.CTkLabel(t_http, text="Hosts Domain:").grid(row=1, column=0, padx=10, pady=8, sticky="w")
        self.domain_entry = ctk.CTkEntry(t_http, width=220)
        self.domain_entry.insert(0, self.config["HTTP"]["domain_alias"])
        self.domain_entry.grid(row=1, column=1, columnspan=2, padx=10, pady=8, sticky="w")

        ctk.CTkButton(t_http, text=self.tr("lbl_net_btn"), command=self.configure_windows_net).grid(row=2, column=0, columnspan=4, padx=10, pady=8, sticky="w")

# === ЧАСТЬ 15 из 31: FTP & HTTP Update Server Pro v1.4.7 (Вкладка Расписание и окно лога) ===
        self.sched_var = ctk.BooleanVar(value=self.config.getboolean("SCHEDULE", "enabled", fallback=True))
        ctk.CTkCheckBox(t_sys, text=self.tr("lbl_sched_on"), variable=self.sched_var).grid(row=0, column=0, padx=10, pady=8, sticky="w")

        ctk.CTkLabel(t_sys, text=self.tr("lbl_daily")).grid(row=0, column=1, padx=10, pady=8, sticky="w")
        self.daily_time_entry = ctk.CTkEntry(t_sys, width=160)
        self.daily_time_entry.insert(0, self.config["SCHEDULE"].get("daily_time", "08:00"))
        self.daily_time_entry.grid(row=0, column=2, padx=10, pady=8, sticky="w")

        self.auto_http_var = ctk.BooleanVar(value=self.config.getboolean("APP", "autostart_http", fallback=True))
        ctk.CTkCheckBox(t_sys, text=self.tr("lbl_auto_http"), variable=self.auto_http_var).grid(row=1, column=0, padx=10, pady=8, sticky="w")

        ctk.CTkLabel(t_sys, text=self.tr("lbl_interval")).grid(row=1, column=1, padx=10, pady=8, sticky="w")
        self.interval_entry = ctk.CTkEntry(t_sys, width=70)
        self.interval_entry.insert(0, self.config["SCHEDULE"].get("interval_minutes", "0"))
        self.interval_entry.grid(row=1, column=2, padx=10, pady=8, sticky="w")

        ctk.CTkButton(self, text=self.tr("save_btn"), width=220, command=self.save_config).pack(pady=4)

        self.log_box = ctk.CTkTextbox(self, height=165, font=("Consolas", 11))
        self.log_box.pack(fill="both", expand=True, padx=12, pady=8)
        self.log(f"{APP_NAME} {APP_VERSION} initialized.")

    def log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        self.after(0, self._append_log, f"[{ts}] {msg}\n")

    def _append_log(self, line):
        if hasattr(self, "log_box") and self.log_box.winfo_exists():
            self.log_box.insert("end", line)
            if int(self.log_box.index("end-1c").split(".")[0]) > 500:
                self.log_box.delete("1.0", "50.0")
            self.log_box.see("end")

# === ЧАСТЬ 16 из 31: FTP & HTTP Update Server Pro v1.4.7 (Запись лога и учёт клиентов с флагом уведомлений) ===
    def _write_client_logfile_safe(self, line):
        with self.log_lock:
            try:
                sz = os.path.getsize(CLIENTS_LOG_FILE) if os.path.exists(CLIENTS_LOG_FILE) else 0
                if sz >= LOG_MAX_BYTES:
                    with open(CLIENTS_LOG_FILE, "w", encoding="utf-8") as f:
                        f.write(f"=== {self.tr('cli_log_auto')} ===\n")
                    self.log_warn_shown = False
                    self.log(self.tr("cli_log_auto"))
                elif sz >= LOG_WARN_BYTES and not self.log_warn_shown:
                    self.log_warn_shown = True
                    self.log(self.tr("cli_log_warn"))
                    if self.tray_icon and self.notify_enabled:
                        try: self.tray_icon.notify(self.tr("cli_log_warn"), APP_NAME)
                        except Exception: pass
                with open(CLIENTS_LOG_FILE, "a", encoding="utf-8") as f:
                    f.write(line)
            except Exception: pass

    def register_client_download(self, client_ip, req_path, file_size):
        clean_file = urllib.parse.unquote(req_path.split("?")[0]).lstrip("/") or "index"
        now_str, full_ts = datetime.now().strftime("%H:%M:%S"), datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._write_client_logfile_safe(f"[{full_ts}] IP: {client_ip} | File: /{clean_file} | Size: {file_size} B\n")
        st = self.client_stats.setdefault(client_ip, {"files": 0, "bytes": 0, "last_time": now_str, "last_file": clean_file})
        st["files"] += 1; st["bytes"] += file_size; st["last_time"] = now_str; st["last_file"] = clean_file
        if time.time() - self.client_notify_ts.get(client_ip, 0) > 180:
            self.client_notify_ts[client_ip] = time.time()
            self.log(f"[CLIENT] {client_ip} -> /{clean_file}")
            if self.tray_icon and self.notify_enabled:
                try: self.tray_icon.notify(self.tr("cli_notify_body").format(ip=client_ip, file=clean_file), self.tr("cli_notify_title"))
                except Exception: pass
        self.after(0, self._refresh_client_indicators, client_ip, clean_file)

# === ЧАСТЬ 17 из 31: FTP & HTTP Update Server Pro v1.4.7 (Обновление индикаторов и запуск HTTP-сервера) ===
    def _refresh_client_indicators(self, last_ip, last_file):
        if hasattr(self, "btn_clients") and self.btn_clients.winfo_exists():
            self.btn_clients.configure(text=f"💻 {self.tr('btn_clients')} ({len(self.client_stats)})")
        if hasattr(self, "cli_status_lbl") and self.cli_status_lbl.winfo_exists():
            self.cli_status_lbl.configure(text=f"{self.tr('cli_last')} {last_ip} ({last_file[:22]})")
        if self.clients_win and self.clients_win.winfo_exists():
            self._populate_clients_box()

    def toggle_http_server(self):
        self.start_http_server() if self.http_server is None else self.stop_http_server()

    def start_http_server(self):
        if self.http_server is not None: return
        ip, port, folder = self.http_ip_combo.get().strip(), int(self.http_port_entry.get().strip()), self.local_dir_entry.get().strip()
        os.makedirs(folder, exist_ok=True)
        app_ref = self
        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **kw): super().__init__(*a, directory=folder, **kw)
            def log_message(self, fmt, *a): pass
            def do_GET(self):
                super().do_GET()
                c_ip = self.client_address[0]
                if c_ip not in ("127.0.0.1", "::1"):
                    f_path = self.translate_path(self.path)
                    f_sz = os.path.getsize(f_path) if os.path.isfile(f_path) else 0
                    app_ref.register_client_download(c_ip, self.path, f_sz)
        try:
            self.http_server = ThreadingHTTPServer((ip, port), Handler)
            threading.Thread(target=self.http_server.serve_forever, daemon=True).start()
            self.http_status_lbl.configure(text=f"{self.tr('http_on')} ({ip}:{port})", text_color="#50fa7b")
            self.btn_toggle_http.configure(text=self.tr("btn_stop"), fg_color="#dc3545", hover_color="#c82333")
            self.update_tray_state()
            self.log(f"HTTP Server started on {ip}:{port} -> {folder}")
        except Exception as e:
            self.log(f"HTTP Start Error: {e}")

# === ЧАСТЬ 18 из 31: FTP & HTTP Update Server Pro v1.4.7 (Остановка HTTP и запуск/остановка FTP) ===
    def stop_http_server(self):
        if self.http_server:
            self.http_server.shutdown(); self.http_server.server_close(); self.http_server = None
            self.http_status_lbl.configure(text=self.tr("http_off"), text_color="#ff5555")
            self.btn_toggle_http.configure(text=self.tr("btn_start"), fg_color="#28a745", hover_color="#218838")
            self.update_tray_state()
            self.log("HTTP Server stopped.")

    def start_ftp_sync(self):
        if not self.is_syncing:
            self.stop_ftp_flag = False
            threading.Thread(target=self.run_ftp_sync, daemon=True).start()

    def stop_ftp_sync(self):
        if self.is_syncing:
            self.stop_ftp_flag = True
            self.log("Stopping FTP sync by user request...")
            try:
                if getattr(self, "active_ftp", None) and self.active_ftp.sock: self.active_ftp.sock.close()
            except Exception: pass

    def trigger_manual_sync(self):
        self.start_ftp_sync() if not self.is_syncing else self.stop_ftp_sync()

    def run_ftp_sync(self):
        self.is_syncing, self.active_ftp = True, None
        self.after(0, self.update_tray_state)
        self.after(0, lambda: self.btn_sync_now.configure(text=self.tr("btn_ftp_stop"), fg_color="#dc3545", hover_color="#c82333"))
        self.after(0, lambda: self.ftp_status_lbl.configure(text=self.tr("ftp_run"), text_color="#f1fa8c"))
        self.after(0, lambda: (self.progress.configure(mode="indeterminate"), self.progress.start()))

# === ЧАСТЬ 19 из 31: FTP & HTTP Update Server Pro v1.4.7 (Соединение с FTP и проверка размер + MDTM) ===
        try:
            ftp = ftplib.FTP(encoding="utf-8")
            self.active_ftp = ftp
            ftp.connect(self.ftp_host_entry.get().strip(), int(self.ftp_port_entry.get().strip()), timeout=7)
            ftp.login(self.ftp_user_entry.get().strip(), self.ftp_pass_entry.get().strip())
            ftp.set_pasv(True)
            self._sync_dir(ftp, self.ftp_remote_entry.get().strip(), self.local_dir_entry.get().strip())
            if not self.stop_ftp_flag: ftp.quit()
            self.log("FTP Sync aborted by user." if self.stop_ftp_flag else "FTP Sync completed successfully.")
        except Exception as e:
            self.log("FTP Sync aborted." if self.stop_ftp_flag else f"FTP Error: {e}")
        finally:
            self.active_ftp = None
            self.is_syncing = False
            self.after(0, self.update_tray_state)
            self.after(0, lambda: (self.progress.stop(), self.progress.configure(mode="determinate"), self.progress.set(0 if self.stop_ftp_flag else 1.0)))
            self.after(0, lambda: self.btn_sync_now.configure(text=self.tr("btn_sync"), fg_color="#1f6aa5", hover_color="#144870"))
            self.after(0, lambda: self.ftp_status_lbl.configure(text=self.tr("ftp_wait"), text_color="#aaaaaa"))

    def _need_download(self, ftp, it, lp):
        r_mtime = None
        try:
            resp = ftp.sendcmd(f"MDTM {it}")
            if resp.startswith("213 "):
                raw = resp.split()[1][:14]
                r_mtime = calendar.timegm(time.strptime(raw, "%Y%m%d%H%M%S"))
        except Exception: pass
        if not os.path.exists(lp): return True, r_mtime
        if os.path.getsize(lp) != ftp.size(it): return True, r_mtime
        if r_mtime is not None and r_mtime > int(os.path.getmtime(lp)) + 2: return True, r_mtime
        return False, r_mtime

# === ЧАСТЬ 20 из 31: FTP & HTTP Update Server Pro v1.4.7 (Рекурсивное скачивание файлов по FTP) ===
    def _sync_dir(self, ftp, r_dir, l_dir):
        if self.stop_ftp_flag: return
        os.makedirs(l_dir, exist_ok=True); ftp.cwd(r_dir)
        try: items = [i for i in ftp.nlst() if i not in (".", "..")]
        except ftplib.error_perm: items = []
        r_set = set(items)
        for it in items:
            if self.stop_ftp_flag: return
            lp, rp, cur = os.path.join(l_dir, it), f"{r_dir.rstrip('/')}/{it}", ftp.pwd()
            try: ftp.cwd(it); ftp.cwd(cur); is_d = True
            except ftplib.error_perm: is_d = False
            if is_d:
                self._sync_dir(ftp, rp, lp); ftp.cwd(r_dir)
            else:
                need_dl, r_mtime = self._need_download(ftp, it, lp)
                if need_dl:
                    self.log(f"Downloading: {rp}")
                    try:
                        with open(lp, "wb") as f:
                            def write_chunk(chunk):
                                if self.stop_ftp_flag: raise InterruptedError("Stopped")
                                f.write(chunk)
                            ftp.retrbinary(f"RETR {it}", write_chunk)
                        if r_mtime is not None: os.utime(lp, (r_mtime, r_mtime))
                    except Exception as e:
                        if os.path.exists(lp): os.remove(lp)
                        if not self.stop_ftp_flag: self.log(f"File error ({it}): {e}")

# === ЧАСТЬ 21 из 31: FTP & HTTP Update Server Pro v1.4.7 (Режим зеркала, планировщик и сеть Windows) ===
        if self.delete_var.get() and not self.stop_ftp_flag:
            for li in os.listdir(l_dir):
                if li not in r_set:
                    op = os.path.join(l_dir, li); shutil.rmtree(op) if os.path.isdir(op) else os.remove(op)

    def setup_schedule_jobs(self):
        schedule.clear()
        if self.sched_var.get():
            for part in self.daily_time_entry.get().strip().split(","):
                t_str = part.strip()
                if len(t_str) == 5 and ":" in t_str: schedule.every().day.at(t_str).do(self.start_ftp_sync)
            m = int(self.interval_entry.get().strip() or 0)
            if m > 0: schedule.every(m).minutes.do(self.start_ftp_sync)

    def start_scheduler_loop(self):
        self.setup_schedule_jobs()
        threading.Thread(target=lambda: [schedule.run_pending() or time.sleep(1) for _ in iter(int, 1)], daemon=True).start()

    def configure_windows_net(self):
        port, dom, ip = self.http_port_entry.get().strip(), self.domain_entry.get().strip(), self.http_ip_combo.get().strip()
        if ip == "0.0.0.0":
            ips = [i for i in self.get_local_ips() if i not in ("0.0.0.0", "127.0.0.1")]
            ip = ips[0] if ips else "127.0.0.1"
        subprocess.run(f'netsh advfirewall firewall add rule name="UpdateServerPro" dir=in action=allow protocol=TCP localport={port}', shell=True)
        try:
            hp = r"C:\Windows\System32\drivers\etc\hosts"
            with open(hp, "r", encoding="utf-8") as f: txt = f.read()
            if dom and dom not in txt:
                with open(hp, "a", encoding="utf-8") as f: f.write(f"\n{ip} {dom}\n")
            self.log(f"Firewall port {port} opened & {ip} {dom} checked in hosts.")
        except PermissionError:
            self.log("Run as Administrator to modify hosts!")

# === ЧАСТЬ 22 из 31: FTP & HTTP Update Server Pro v1.4.7 (Переключатель уведомлений и меню трея) ===
    def toggle_tray_notify(self, icon=None, item=None):
        self.notify_enabled = not self.notify_enabled
        self.config["APP"]["tray_notify"] = str(self.notify_enabled)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f: self.config.write(f)
        self.log(f"Tray notifications: {'ON' if self.notify_enabled else 'OFF'}")
        if self.tray_icon: self.tray_icon.update_menu()

    def hide_to_tray(self):
        self.withdraw()
        if not self.tray_icon:
            menu = pystray.Menu(
                pystray.MenuItem(self.tr("tray_open"), lambda: self.restore_from_tray(False), default=True),
                pystray.MenuItem(f"💻 {self.tr('btn_clients')}", lambda: self.after(0, self.open_clients_from_tray)),
                pystray.MenuItem(self.tr("tray_settings"), lambda: self.restore_from_tray(True)),
                pystray.MenuItem(self.tr("tray_notify"), self.toggle_tray_notify, checked=lambda item: self.notify_enabled),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem(f"▶ {self.tr('btn_start')}", lambda: self.after(0, self.start_http_server), enabled=lambda item: self.http_server is None),
                pystray.MenuItem(f"■ {self.tr('btn_stop')}", lambda: self.after(0, self.stop_http_server), enabled=lambda item: self.http_server is not None),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem(f"⬇ {self.tr('btn_sync')}", lambda: self.after(0, self.start_ftp_sync), enabled=lambda item: not self.is_syncing),
                pystray.MenuItem(f"✕ {self.tr('btn_ftp_stop')}", lambda: self.after(0, self.stop_ftp_sync), enabled=lambda item: self.is_syncing),
                pystray.MenuItem(self.tr("tray_test"), lambda: self.after(0, self.test_server_health), enabled=lambda item: self.http_server is not None),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Exit", self.quit_app)
            )
            cur_icon = self.icon_green if self.http_server else self.icon_red
            self.tray_icon = pystray.Icon(APP_NAME, cur_icon, f"{APP_NAME} v1.4.7", menu)
            threading.Thread(target=self.tray_icon.run, daemon=True).start()

# === ЧАСТЬ 23 из 31: FTP & HTTP Update Server Pro v1.4.7 (Восстановление из трея и окно Клиенты) ===
    def open_clients_from_tray(self):
        self.restore_from_tray(False)
        self.after(100, self.show_clients_window)

    def restore_from_tray(self, open_settings=False):
        if self.tray_icon:
            self.tray_icon.visible = False; self.tray_icon.stop(); self.tray_icon = None
        self.after(0, self.deiconify)
        if open_settings: self.after(50, lambda: self.tabs.set(self.tr("tab_http")))

    def _get_log_size_text(self):
        sz = os.path.getsize(CLIENTS_LOG_FILE) if os.path.exists(CLIENTS_LOG_FILE) else 0
        val = f"{sz / (1024 * 1024):.2f} MB" if sz >= 1024 * 1024 else f"{sz / 1024:.1f} KB"
        return f"{self.tr('cli_log_sz')} {val} / 10.0 MB"

    def show_clients_window(self):
        if self.clients_win and self.clients_win.winfo_exists():
            self.clients_win.focus(); self._populate_clients_box(); return
        win = ctk.CTkToplevel(self); win.title(self.tr("cli_win_title")); win.resizable(False, False)
        self.clients_win = win
        self.center_window(win, 780, 500, parent=self); win.transient(self)
        if os.path.exists(self.ico_path): win.after(200, lambda: win.iconbitmap(self.ico_path))
        ctk.CTkLabel(win, text=self.tr("cli_hdr"), font=("Segoe UI", 14, "bold"), text_color="#50fa7b").pack(pady=(12, 2))
        self.cli_log_sz_lbl = ctk.CTkLabel(win, text=self._get_log_size_text(), font=("Segoe UI", 11), text_color="#f1fa8c")
        self.cli_log_sz_lbl.pack(pady=(0, 4))
        ctk.CTkLabel(win, text=self.tr("cli_col_hdr"), font=("Consolas", 12, "bold"), text_color="#8be9fd").pack(anchor="w", padx=22)
        self.cli_box = ctk.CTkTextbox(win, width=736, height=320, font=("Consolas", 12), wrap="none")
        self.cli_box.pack(padx=20, pady=6)
        self._populate_clients_box()
        bf = ctk.CTkFrame(win, fg_color="transparent"); bf.pack(pady=8)
        ctk.CTkButton(bf, text=self.tr("cli_clear"), width=140, fg_color="#6272a4", hover_color="#44475a", command=self.clear_clients_stats).pack(side="left", padx=6)
        ctk.CTkButton(bf, text=self.tr("cli_open_log"), width=145, fg_color="#1f6aa5", command=self.open_clients_logfile).pack(side="left", padx=6)
        ctk.CTkButton(bf, text=self.tr("cli_del_log"), width=165, fg_color="#dc3545", hover_color="#c82333", command=self.clear_clients_logfile).pack(side="left", padx=6)
        ctk.CTkButton(bf, text=self.tr("close_btn"), width=120, command=win.destroy).pack(side="left", padx=6)

# === ЧАСТЬ 24 из 31: FTP & HTTP Update Server Pro v1.4.7 (Заполнение таблицы клиентов и очистка лога) ===
    def _populate_clients_box(self):
        if not (self.clients_win and self.clients_win.winfo_exists()): return
        if hasattr(self, "cli_log_sz_lbl") and self.cli_log_sz_lbl.winfo_exists():
            self.cli_log_sz_lbl.configure(text=self._get_log_size_text())
        self.cli_box.configure(state="normal"); self.cli_box.delete("1.0", "end")
        if not self.client_stats:
            self.cli_box.insert("end", f"\n  {self.tr('cli_empty')}\n")
        else:
            for ip, d in sorted(self.client_stats.items(), key=lambda x: x[1]["last_time"], reverse=True):
                mb = d["bytes"] / (1024 * 1024)
                self.cli_box.insert("end", f"{ip:<18} | {d['last_time']} | {d['files']:<6} | {mb:<10.2f} | {d['last_file']}\n")
        self.cli_box.configure(state="disabled")

    def clear_clients_stats(self):
        self.client_stats.clear(); self.client_notify_ts.clear()
        self.btn_clients.configure(text=f"💻 {self.tr('btn_clients')} (0)")
        self.cli_status_lbl.configure(text=self.tr("cli_idle"))
        self._populate_clients_box()

    def clear_clients_logfile(self):
        with self.log_lock:
            try:
                if os.path.exists(CLIENTS_LOG_FILE): os.remove(CLIENTS_LOG_FILE)
                self.log_warn_shown = False
                self.log(self.tr("cli_log_cleared"))
            except Exception as e:
                self.log(f"Log delete error: {e}")
        self._populate_clients_box()

# === ЧАСТЬ 25 из 31: FTP & HTTP Update Server Pro v1.4.7 (Открытие лога, тест сервера и выход) ===
    def open_clients_logfile(self):
        if not os.path.exists(CLIENTS_LOG_FILE):
            with open(CLIENTS_LOG_FILE, "w", encoding="utf-8") as f: f.write("=== Client Connections Log ===\n")
        os.startfile(CLIENTS_LOG_FILE)

    def test_server_health(self):
        import webbrowser
        ip = self.http_ip_combo.get().strip()
        test_ip = "127.0.0.1" if ip in ("0.0.0.0", "") else ip
        port, folder = self.http_port_entry.get().strip(), self.local_dir_entry.get().strip()
        url = f"http://{test_ip}:{port}/" if port != "80" else f"http://{test_ip}/"
        files_cnt = sum(len(f) for _, _, f in os.walk(folder)) if os.path.exists(folder) else 0
        try:
            code = urllib.request.urlopen(url, timeout=3).getcode()
            self.log(f"[TEST] HTTP OK (Code {code}) | URL: {url} | Files: {files_cnt}")
            webbrowser.open(url)
        except Exception as e:
            self.log(f"[TEST] HTTP OFFLINE: {e} | Files: {files_cnt}")
            self.restore_from_tray(False)

    def quit_app(self):
        if self.tray_icon: self.tray_icon.visible = False; self.tray_icon.stop()
        os._exit(0)

# === ЧАСТЬ 26 из 31: FTP & HTTP Update Server Pro v1.4.7 (Окно О программе и окно Инструкции) ===
    def show_about_window(self):
        win = ctk.CTkToplevel(self); win.title(self.tr("btn_about")); win.resizable(False, False)
        self.center_window(win, 640, 560, parent=self); win.transient(self); win.after(50, win.grab_set)
        if os.path.exists(self.ico_path): win.after(200, lambda: win.iconbitmap(self.ico_path))
        ctk.CTkLabel(win, text=f"{APP_NAME} — {self.tr('about_sub')}", font=("Segoe UI", 15, "bold"), text_color="#4da6ff", wraplength=590).pack(pady=(16, 2))
        ctk.CTkLabel(win, text=f"Версия: {APP_VERSION} | Дата: {APP_DATE}", font=("Segoe UI", 12), text_color="#cccccc").pack(pady=(0, 10))
        dev_f = ctk.CTkFrame(win, fg_color="transparent"); dev_f.pack(fill="x", padx=28, pady=(2, 8))
        ctk.CTkLabel(dev_f, text=self.tr("dev_lbl"), font=("Segoe UI", 12), text_color="#e0e0e0").pack(anchor="w")
        ctk.CTkLabel(dev_f, text=self.tr("dev_name"), font=("Segoe UI", 14, "bold"), text_color="#50fa7b").pack(anchor="w", pady=(2, 2))
        ctk.CTkLabel(dev_f, text=self.tr("dev_pos"), font=("Segoe UI", 11), text_color="#cccccc", justify="left").pack(anchor="w")
        for lbl, txt in [(self.tr("tech_lbl"), self.tr("tech_txt")), (self.tr("purp_lbl"), self.tr("purp_txt"))]:
            box = ctk.CTkFrame(win, fg_color="#2b2d30", corner_radius=8); box.pack(fill="x", padx=25, pady=6)
            ctk.CTkLabel(box, text=lbl, font=("Segoe UI", 12, "bold"), text_color="#4da6ff").pack(anchor="w", padx=12, pady=(8, 2))
            ctk.CTkLabel(box, text=txt, font=("Segoe UI", 11), wraplength=560, justify="left").pack(anchor="w", padx=12, pady=(0, 8))
        ctk.CTkButton(win, text=self.tr("close_btn"), width=160, command=win.destroy).pack(pady=14)

    def show_help_window(self):
        content = DEFAULT_HELP.get(self.cur_lang, DEFAULT_HELP["RU"])
        with open(f"help_{self.cur_lang}.txt", "w", encoding="utf-8") as f: f.write(content)
        win = ctk.CTkToplevel(self); win.title(self.tr("help_title")); win.resizable(False, False)
        self.center_window(win, 740, 560, parent=self); win.transient(self); win.after(50, win.grab_set)
        if os.path.exists(self.ico_path): win.after(200, lambda: win.iconbitmap(self.ico_path))
        ctk.CTkLabel(win, text=self.tr("help_title"), font=("Segoe UI", 15, "bold"), text_color="#4da6ff", wraplength=690).pack(pady=(14, 8))
        tb = ctk.CTkTextbox(win, width=690, height=420, font=("Segoe UI", 12), wrap="word"); tb.pack(padx=20, pady=5)
        tb.insert("1.0", content); tb.configure(state="disabled")
        ctk.CTkButton(win, text=self.tr("close_btn"), width=160, command=win.destroy).pack(pady=12)

# === ЧАСТЬ 27 из 31: FTP & HTTP Update Server Pro v1.4.7 (Руководство на RU — Шаги 1-3) ===
DEFAULT_HELP = {
    "RU": (
        "ПОШАГОВОЕ РУКОВОДСТВО ПОЛЬЗОВАТЕЛЯ — FTP & HTTP Update Server Pro v1.4.7\n"
        "========================================================================\n\n"
        "ШАГ 1. НАСТРОЙКА ПОДКЛЮЧЕНИЯ К ГОЛОВНОМУ FTP-СЕРВЕРУ (Вкладка «Настройки FTP»)\n"
        " • FTP Host: укажите IP-адрес головного сервера обновлений (например, 192.168.7.48).\n"
        " • Port: стандартный порт FTP — 21.\n"
        " • User / Login и Password: учетные данные для чтения каталога обновлений (например, ftp / ftp).\n"
        " • FTP Dir: папка на удаленном сервере (по умолчанию «/» — корневой каталог).\n"
        " • Local Dir: локальная папка на вашем ПК, куда скачиваются и откуда раздаются файлы (например, d:\\OPEN\\domain\\esd).\n"
        " • Умная синхронизация (Размер + MDTM): программа сверяет и вес файла, и дату его изменения на сервере — обновляются даже файлы с прежним размером.\n"
        " • Режим зеркала: если галочка включена, файлы, удаленные на головном FTP, будут удаляться и в вашей локальной папке. Если снята — программа только добавляет новые и обновляет измененные файлы.\n\n"
        "ШАГ 2. НАСТРОЙКА ЛОКАЛЬНОГО HTTP-СЕРВЕРА И СЕТИ (Вкладка «Локальный сервер и Сеть»)\n"
        " • IP прослушивания (подсеть): выберите «0.0.0.0», чтобы сервер принимал запросы как с этого ПК (127.0.0.1), так и со всех сетевых карт филиала.\n"
        " • HTTP Port: укажите «80» (стандартный веб-порт для клиентских программ).\n"
        " • Hosts Domain: доменное имя сервера обновлений (например, cbsupdate.turonbank.uz).\n"
        " • Кнопка «Записать в Hosts + Открыть порт Firewall»: запустите программу от имени Администратора и нажмите эту кнопку один раз, чтобы открыть 80-й порт в Брандмауэре Windows для клиентских машин.\n\n"
        "ШАГ 3. НАСТРОЙКА РАСПИСАНИЯ И АВТОЗАПУСКА (Вкладка «Расписание и Система»)\n"
        " • Включить автосинхронизацию: активирует автоматическое скачивание обновлений без участия оператора.\n"
        " • Время запуска: укажите точное время через запятую в формате ЧЧ:ММ (например, 08:00, 14:00).\n"
        " • Интервал (мин): периодическая проверка каждые N минут (укажите 0, если запуск нужен только по точному времени).\n"
        " • Автозапуск HTTP-сервера при старте: автоматически запускает раздачу файлов сразу при открытии программы.\n"
        " • После любых изменений обязательно нажмите кнопку «Сохранить все настройки».\n\n"

# === ЧАСТЬ 28 из 31: FTP & HTTP Update Server Pro v1.4.7 (Руководство на RU — Шаги 4-5) ===
        "ШАГ 4. НАСТРОЙКА КЛИЕНТСКИХ КОМПЬЮТЕРОВ И РАБОТА В ТРЕЕ\n"
        " • На клиентских ПК в файле C:\\Windows\\System32\\drivers\\etc\\hosts должна быть запись: <IP_этого_сервера> cbsupdate.turonbank.uz\n"
        " • Нажмите «В трей», чтобы свернуть программу в фоновый режим. Зеленый флажок в трее означает, что HTTP-раздача работает; красный флажок — сервер остановлен.\n"
        " • Через меню правой кнопки мыши на флажке в трее можно запускать/останавливать службы, включать/отключать «Уведомления в трее» и выполнять «Тест сервера».\n\n"
        "ШАГ 5. МОНИТОРИНГ КЛИЕНТОВ (IP) И ЗАЩИТА ОТ ПЕРЕПОЛНЕНИЯ ЛОГОВ\n"
        " • Кнопка «Клиенты»: открывает окно мониторинга ПК в локальной сети, которые подключались и скачивали обновления (IP-адрес, время, количество файлов, объем в МБ и последний файл).\n"
        " • Полный журнал подключений сохраняется в файл clients_log.txt рядом с программой.\n"
        " • Защита от переполнения: при достижении размера 5 МБ программа выдает предупреждение о необходимости очистки; если файл достигнет 10 МБ — он очистится автоматически.\n"
        " • В окне «Клиенты» доступны кнопки «Очистить список», «Открыть лог» и «Удалить файл лога»."
    ),

# === ЧАСТЬ 29 из 31: FTP & HTTP Update Server Pro v1.4.7 (Руководство на UZ — Шаги 1-5) ===
    "UZ": (
        "FOYDALANUVCHI UCHUN BOSQICHMA-BOSQICH QO'LLANMA — FTP & HTTP Update Server Pro v1.4.7\n"
        "=====================================================================================\n\n"
        "1-BOSQICH. BOSH FTP-SERVERGA ULANISHNI SOZLASH («FTP sozlamalari» bo'limi)\n"
        " • FTP Host: bosh yangilanishlar serverining IP-manzilini kiriting (masalan, 192.168.7.48).\n"
        " • Port: standart FTP porti — 21.\n"
        " • User / Login va Password: FTP katalogini o'qish uchun login va parol (masalan, ftp / ftp).\n"
        " • FTP Dir: masofaviy serverdagi papka (standart holatda «/» — asosiy katalog).\n"
        " • Local Dir: fayllar yuklanadigan va mijozlarga tarqatiladigan mahalliy papka (masalan, d:\\OPEN\\domain\\esd).\n"
        " • Aqlli sinxronlash (Hajm + MDTM): dastur fayl hajmini ham, serverdagi o'zgartirilgan sanasini ham tekshiradi.\n"
        " • Ko'zgu rejimi: belgilansa, bosh FTP-serverda o'chirilgan fayllar mahalliy papkadan ham o'chiriladi.\n\n"
        "2-BOSQICH. MAHALLIY HTTP-SERVER VA TARMOQNI SOZLASH («Mahalliy server va Tarmoq» bo'limi)\n"
        " • Tinglash IP-manzili: barcha tarmoq interfeyslaridan so'rovlarni qabul qilish uchun «0.0.0.0» ni tanlang.\n"
        " • HTTP Port: mijoz dasturlari uchun standart «80» portini ko'rsating.\n"
        " • Hosts Domain: yangilanishlar serverining domen nomi (masalan, cbsupdate.turonbank.uz).\n"
        " • «Hosts ga yozish + Firewall portini ochish» tugmasi: Windows Firewall da 80-portni ochish uchun Administrator nomidan bir marta bosing.\n\n"
        "3-BOSQICH. JADVAL VA AVTOISHGA TUSHIRISHNI SOZLASH («Jadval va Tizim» bo'limi)\n"
        " • Jadval bo'yicha avtosinxronlashni yoqish: avtomatik yuklashni faollashtiradi.\n"
        " • Ishga tushish vaqti: aniq vaqtlarni vergul bilan SS:DD formatida kiriting (masalan, 08:00, 14:00).\n"
        " • Interval (daq): har N daqiqada tekshirish (faqat aniq vaqtda ishlashi uchun 0 qoldiring).\n"
        " • Dastur ochilganda HTTP serverni yoqish: dastur ochilishi bilan tarqatishni avtomatik boshlaydi.\n\n"
        "4-BOSQICH. MIJOZ KOMPYUTERLARI VA TREYDA ISHLASH\n"
        " • Mijoz kompyuterlaridagi C:\\Windows\\System32\\drivers\\etc\\hosts faylida: <ushbu_server_IP> cbsupdate.turonbank.uz yozuvi bo'lishi kerak.\n"
        " • Treydagi bayroqcha menyusidan xizmatlarni boshqarish va «Treydagi bildirishnomalar» ni yoqish/o'chirish mumkin.\n\n"
        "5-BOSQICH. MIJOZLAR MONITORI (IP) VA LOG TO'LIB KETISHIDAN HIMOYA\n"
        " • «Mijozlar» tugmasi: tarmoqdagi yangilanishlarni yuklab olgan kompyuterlar ro'yxatini ko'rsatadi (5 MB da ogohlantirish, 10 MB da avtotozalash)."
    ),

# === ЧАСТЬ 30 из 31: FTP & HTTP Update Server Pro v1.4.7 (Руководство на EN — Шаги 1-3) ===
    "EN": (
        "STEP-BY-STEP USER MANUAL — FTP & HTTP Update Server Pro v1.4.7\n"
        "===============================================================\n\n"
        "STEP 1. CONFIGURE MAIN FTP CONNECTION («FTP Settings» Tab)\n"
        " • FTP Host: enter the IP address of the main update server (e.g., 192.168.7.48).\n"
        " • Port: standard FTP port is 21.\n"
        " • User / Login & Password: credentials with read access to the update directory (e.g., ftp / ftp).\n"
        " • FTP Dir: remote directory path (default «/» for root folder).\n"
        " • Local Dir: local folder where updates are saved and served from (e.g., d:\\OPEN\\domain\\esd).\n"
        " • Smart Sync (Size + MDTM): compares both file size and server modification timestamp, refreshing even same-sized updated files.\n"
        " • Mirror Mode: if checked, files deleted on the main FTP are also removed locally. If unchecked, only new and modified files are downloaded.\n\n"
        "STEP 2. CONFIGURE LOCAL HTTP SERVER & NETWORK («Local Server & Network» Tab)\n"
        " • Bind IP (Subnet): select «0.0.0.0» to accept connections from both localhost (127.0.0.1) and all branch network adapters.\n"
        " • HTTP Port: set to «80» (standard HTTP port for client software).\n"
        " • Hosts Domain: update server domain alias (e.g., cbsupdate.turonbank.uz).\n"
        " • «Write Hosts + Open Firewall Port»: run the app as Administrator and click once to open TCP port 80 in Windows Firewall for LAN clients.\n\n"
        "STEP 3. CONFIGURE SCHEDULE & AUTO-START («Schedule & System» Tab)\n"
        " • Enable Auto-Sync Scheduler: activates unattended scheduled update downloads.\n"
        " • Daily Times: enter comma-separated times in HH:MM format (e.g., 08:00, 14:00).\n"
        " • Interval (min): periodic check every N minutes (set to 0 to use daily times only).\n"
        " • Auto-start HTTP server on launch: automatically starts serving files as soon as the app opens.\n"
        " • Always click «Save All Settings» after making changes.\n\n"

# === ЧАСТЬ 31 из 31: FTP & HTTP Update Server Pro v1.4.7 (Руководство на EN — Шаги 4-5 и точка входа) ===
        "STEP 4. CLIENT WORKSTATIONS & SYSTEM TRAY OPERATION\n"
        " • Client PCs must have the following line in C:\\Windows\\System32\\drivers\\etc\\hosts: <This_Server_IP> cbsupdate.turonbank.uz\n"
        " • Click «To Tray» to minimize to background mode. A green flag in the tray indicates HTTP is running; a red flag means stopped.\n"
        " • Right-click the tray flag to Start/Stop services, toggle «Tray Notifications», or run «Test Server».\n\n"
        "STEP 5. CLIENT MONITOR (IP) & LOG OVERFLOW PROTECTION\n"
        " • «Clients» button: opens a live monitor of LAN PCs downloading updates (IP address, time, file count, MB volume, and last file).\n"
        " • Full connection history is saved to clients_log.txt next to the executable (warns at 5 MB, auto-clears at 10 MB).\n"
        " • Inside the «Clients» window you can use «Clear List», «Open Log», or «Delete Log File» at any time."
    )
}

if __name__ == "__main__":
    app = UpdateServerProApp()
    app.mainloop()

