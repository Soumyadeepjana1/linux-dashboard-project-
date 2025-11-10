#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk
import psutil
import subprocess
import requests
import platform
import threading
import time

# Colors
BG_COLOR = "#1e1e2f"
FG_COLOR = "#e6eef3"
ACCENT_COLOR = "#00b894"

# ---------- Helper Functions ----------
def get_gpu_usage():
    try:
        out = subprocess.check_output([
            "nvidia-smi",
            "--query-gpu=utilization.gpu",
            "--format=csv,noheader,nounits"
        ])
        return int(out.decode().strip())
    except:
        return 0

def get_battery_info():
    battery = psutil.sensors_battery()
    if battery:
        return f"{battery.percent}% {'Charging' if battery.power_plugged else 'Discharging'}"
    return "N/A"

def get_temp():
    try:
        temps = psutil.sensors_temperatures()
        cpu = temps.get("coretemp", [{}])[0].get("current")
        return f"{cpu}°C" if cpu else "N/A"
    except:
        return "N/A"

def get_public_ip():
    try:
        return requests.get("https://api.ipify.org", timeout=2).text
    except:
        return "Offline"

def get_network_speed(prev):
    net = psutil.net_io_counters()
    rx, tx = net.bytes_recv, net.bytes_sent
    down = (rx - prev[0]) / 1024
    up = (tx - prev[1]) / 1024
    return down, up, (rx, tx)

# ---------- Main GUI Class ----------
class LinuxDashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Linux System Resource Monitor")
        self.configure(bg=BG_COLOR)
        self.geometry("700x600")
        self.resizable(False, False)

        self.net_prev = (0,0)
        self.create_widgets()
        threading.Thread(target=self.update_stats, daemon=True).start()

    def create_widgets(self):
        # Title
        tk.Label(self, text="Linux System Dashboard", font=("Segoe UI", 16, "bold"),
                 bg=BG_COLOR, fg=ACCENT_COLOR).pack(pady=10)

        # System Info Frame
        self.sys_frame = tk.Frame(self, bg=BG_COLOR)
        self.sys_frame.pack(fill=tk.X, padx=20, pady=5)

        self.user_label = tk.Label(self.sys_frame, text="", bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.user_label.pack(fill=tk.X)
        self.os_label = tk.Label(self.sys_frame, text="", bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.os_label.pack(fill=tk.X)
        self.ip_label = tk.Label(self.sys_frame, text="", bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.ip_label.pack(fill=tk.X)
        self.pub_ip_label = tk.Label(self.sys_frame, text="", bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.pub_ip_label.pack(fill=tk.X)

        # Resource Bars Frame
        self.bar_frame = tk.Frame(self, bg=BG_COLOR)
        self.bar_frame.pack(fill=tk.X, padx=20, pady=10)

        # CPU
        tk.Label(self.bar_frame, text="CPU Usage:", bg=BG_COLOR, fg=FG_COLOR).grid(row=0, column=0, sticky="w")
        self.cpu_bar = ttk.Progressbar(self.bar_frame, orient="horizontal", length=400, mode="determinate")
        self.cpu_bar.grid(row=0, column=1, pady=5)

        # RAM
        tk.Label(self.bar_frame, text="RAM Usage:", bg=BG_COLOR, fg=FG_COLOR).grid(row=1, column=0, sticky="w")
        self.ram_bar = ttk.Progressbar(self.bar_frame, orient="horizontal", length=400, mode="determinate")
        self.ram_bar.grid(row=1, column=1, pady=5)

        # Disk
        tk.Label(self.bar_frame, text="Disk Usage:", bg=BG_COLOR, fg=FG_COLOR).grid(row=2, column=0, sticky="w")
        self.disk_bar = ttk.Progressbar(self.bar_frame, orient="horizontal", length=400, mode="determinate")
        self.disk_bar.grid(row=2, column=1, pady=5)

        # GPU
        tk.Label(self.bar_frame, text="GPU Usage:", bg=BG_COLOR, fg=FG_COLOR).grid(row=3, column=0, sticky="w")
        self.gpu_bar = ttk.Progressbar(self.bar_frame, orient="horizontal", length=400, mode="determinate")
        self.gpu_bar.grid(row=3, column=1, pady=5)

        # Other stats frame
        self.stat_frame = tk.Frame(self, bg=BG_COLOR)
        self.stat_frame.pack(fill=tk.X, padx=20, pady=10)

        self.temp_label = tk.Label(self.stat_frame, text="", bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.temp_label.pack(fill=tk.X)
        self.battery_label = tk.Label(self.stat_frame, text="", bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.battery_label.pack(fill=tk.X)
        self.net_label = tk.Label(self.stat_frame, text="", bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.net_label.pack(fill=tk.X)
        self.users_label = tk.Label(self.stat_frame, text="", bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.users_label.pack(fill=tk.X)

    def update_stats(self):
        while True:
            # System info
            self.user_label.config(text=f"User: {platform.node()} / {psutil.Process().username()}")
            self.os_label.config(text=f"OS: {platform.platform()}")
            self.ip_label.config(text=f"Local IP: {psutil.net_if_addrs()['lo'][0].address if 'lo' in psutil.net_if_addrs() else 'Unknown'}")
            self.pub_ip_label.config(text=f"Public IP: {get_public_ip()}")

            # Resource usage
            self.cpu_bar["value"] = psutil.cpu_percent()
            self.ram_bar["value"] = psutil.virtual_memory().percent
            self.disk_bar["value"] = psutil.disk_usage('/').percent
            self.gpu_bar["value"] = get_gpu_usage()

            # Other stats
            self.temp_label.config(text=f"CPU Temp: {get_temp()}")
            self.battery_label.config(text=f"Battery: {get_battery_info()}")
            down, up, self.net_prev = get_network_speed(self.net_prev)
            self.net_label.config(text=f"Network Speed: ↓ {down:.1f} KB/s  ↑ {up:.1f} KB/s")

            try:
                users = subprocess.check_output(["who"]).decode().strip()
            except:
                users = "N/A"
            self.users_label.config(text=f"Logged-in Users:\n{users}")

            time.sleep(1)

# ---------- Main ----------
if __name__ == "__main__":
    app = LinuxDashboard()
    style = ttk.Style(app)
    style.theme_use("clam")
    style.configure("TProgressbar", thickness=20, troughcolor="#0f1115", background=ACCENT_COLOR)
    app.mainloop()
