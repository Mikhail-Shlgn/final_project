import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import err_handler as eh

T_TXT = "tttest_err.txt"
trigger = False
received = ""

def testf_callback(msg):
    global trigger, received
    trigger = True
    received = msg

def run():
    global trigger, received
    if os.path.exists(T_TXT): os.remove(T_TXT)
    trigger = False
    received = ""
    
    eh.log_err(T_TXT, "NET", "Критический сбой брокера", testf_callback)
    
    with open(T_TXT, "r", encoding="utf-8") as f:
        content = f.read()
        
    assert "[NET] Критический сбой брокера" in content, "Лог не записан в текстовый файл!"
    assert trigger == True, "Ошибка проигнорирована!"
    assert "[NET] Критический сбой брокера" in received, "Текст переданной ошибки искажен!"
    
    if os.path.exists(T_TXT): os.remove(T_TXT)

if __name__ == "__main__":
    run()
