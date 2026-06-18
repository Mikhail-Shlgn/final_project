import os
import csv
from datetime import datetime

def save(filename, dev_id, val, status):
    if not filename.endswith('.csv'):
        filename += '.csv'
    
    now = datetime.now()
    dt = now.strftime("%Y-%m-%d")
    tm = now.strftime("%H:%M:%S")
    
    head = not os.path.exists(filename)
    try:
        with open(filename, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if head:
                w.writerow(["Дата", "Время", "Устройство", "Значение", "Статус"])
            w.writerow([dt, tm, dev_id, val, status])
    except:
        pass
