import os
from datetime import datetime

F_CODES = "err_codes.txt"

def load_codes():
    codes = {}
    if os.path.exists(F_CODES):
        with open(F_CODES, "r", encoding="utf-8") as f:
            for line in f:
                if ":" in line:
                    k, v = line.strip().split(":", 1)
                    codes[k] = v
    return codes

E_DICT = load_codes()

def log_err(filename, src, txt, cb):
    if not filename.endswith('.txt'):
        filename += '.txt'
        
    tm = datetime.now().strftime("%H:%M:%S")
    err_str = f"[{tm}] [{src}] {txt}"
    
    try:
        with open(filename, "a", encoding="utf-8") as f:
            f.write(err_str + "\n")
    except:
        pass
        
    cb(err_str)
