import tkinter as tk
from tkinter import scrolledtext
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.dates as mdates

import config as cfg
from mqtt_client import MqttDriver
import err_handler as eh
import db

points = {d: {"times": [], "vals": [], "is_real": []} for d in cfg.DEVS}
current_data = {}

mqtt_drv = MqttDriver(cfg.BROKER, cfg.PORT, cfg.TOPICS, cfg.REQ_TOPIC)

def get_fnames():
    d_file = ent_data.get().strip() or "data_log.csv"
    e_file = ent_err.get().strip() or "errors_log.txt"
    return d_file, e_file

def f_request():
    now = datetime.now()
    f_data, f_err = get_fnames()
    
    if not points or not all(d in points for d in cfg.DEVS):
        next_request()
        return

    for d in cfg.DEVS:
        if d in current_data:
            val = current_data[d]
            real = True
        else:
            eh.log_err(f_err, "REQ", f"Таймаут датчика {d}", error_detect)
            val = points[d]["vals"][-1] if points[d]["vals"] else 0.0
            real = False
            
        points[d]["times"].append(now)
        points[d]["vals"].append(val)
        points[d]["is_real"].append(real)
        
        db.save(f_data, f"esp32/{d}", val, real)
        
        if len(points[d]["times"]) > cfg.MAX_PTS:
            for k in points[d]: points[d][k].pop(0)
            
    update_plot()
    next_request()

def next_request():
    current_data.clear()
    mqtt_drv.send_req()
    root.after(cfg.TIMEOUT_MS, f_request)

def data_received(dev_id, val):
    if dev_id in cfg.DEVS:
        current_data[dev_id] = val

def update_plot():
    ax.clear()
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
    
    colors = ["#1f77b4",
              "#2ca02c",
              "#d9cb00",
              "#ff7f0e",
              "#d62728",
              "#5f4777"]

    has_data = False
    if points:
        for idx, d in enumerate(cfg.DEVS):
            t_arr, v_arr, r_arr = points[d]["times"], points[d]["vals"], points[d]["is_real"]
            if not t_arr: continue
            has_data = True
            
            #Цвет для датчиков
            dev_color = colors[idx % len(colors)]
            
            #Сплошная линия
            ax.plot(t_arr, v_arr, linestyle="-", color=dev_color, linewidth=2, label=d)
            
            #Маркеры,в зависимости от статуса
            for i in range(len(t_arr)):
                m_color = dev_color if r_arr[i] else "#ffffff" # Реальная — цветная, пропуск — белая внутри
                m_edge = dev_color if r_arr[i] else "red"      # Аварийный маркер подсветим красным ободком
                ax.plot(t_arr[i], v_arr[i], marker='o', markersize=6, 
                        markerfacecolor=m_color, markeredgecolor=m_edge)

            i = 0
            while i < len(t_arr) - 1:
                #Пунктирная линия для мнимых точек
                if not r_arr[i] or not r_arr[i+1]:
                    t_seg = t_arr[i:i+2]
                    v_seg = v_arr[i:i+2]
                    ax.plot(t_seg, v_seg, linestyle="--", color="#FFFFFF", linewidth=1.5)
                i += 1
                
    if has_data: 
        ax.legend(loc="upper left")
        
    fig.autofmt_xdate()
    canvas.draw()


def error_detect(err_msg):
    def append_text():
        err_box.config(state="normal")
        err_box.insert(tk.END, err_msg + "\n")
        err_box.see(tk.END)
        err_box.config(state="disabled")
    root.after(0, append_text)


def clear_plot():
    global points
    points = {d: {"times": [], "vals": [], "is_real": []} for d in cfg.DEVS}
    current_data.clear()
    update_plot()

def clear_errors():
    err_box.config(state="normal")
    err_box.delete("1.0", tk.END)
    err_box.config(state="disabled")


root = tk.Tk()
root.title("MQTT database")
root.geometry("1100x600")

f_top = tk.Frame(root, bg="#eee")
f_top.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

tk.Label(f_top, text="Файл данных:", bg="#eee").pack(side=tk.LEFT, padx=2)
ent_data = tk.Entry(f_top, width=15)
ent_data.insert(0, "data_log.csv")
ent_data.pack(side=tk.LEFT, padx=5)

tk.Label(f_top, text="Файл ошибок:", bg="#eee").pack(side=tk.LEFT, padx=2)
ent_err = tk.Entry(f_top, width=15)
ent_err.insert(0, "errors_log.txt")
ent_err.pack(side=tk.LEFT, padx=5)

tk.Frame(f_top, width=2, bd=1, relief=tk.SUNKEN, bg="#aaa").pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=2)

btn_clear_plot = tk.Button(f_top, text="Очистить график", command=clear_plot, bg="#d9f0ff", fg="#004080")
btn_clear_plot.pack(side=tk.LEFT, padx=5)

btn_clear_err = tk.Button(f_top, text="Очистить ошибки", command=clear_errors, bg="#ffe3e3", fg="#800000")
btn_clear_err.pack(side=tk.LEFT, padx=5)

f_left = tk.Frame(root)
f_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

fig, ax = plt.subplots(figsize=(6, 4))
canvas = FigureCanvasTkAgg(fig, master=f_left)
canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

f_right = tk.Frame(root, width=320)
f_right.pack(side=tk.RIGHT, fill=tk.Y)

tk.Label(f_right, text="Журнал ошибок / Пропусков", fg="black", font=("Arial", 11, "bold")).pack(anchor="c", padx=5)
err_box = scrolledtext.ScrolledText(f_right, width=38, bg="white", fg="black", font=("Courier", 9), state="disabled")
err_box.pack(fill=tk.Y, expand=True, padx=5, pady=5)

mqtt_drv.start(data_received, error_detect, get_fnames)
root.after(1000, next_request)

root.mainloop()
