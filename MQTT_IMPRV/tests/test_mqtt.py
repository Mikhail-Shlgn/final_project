import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mqtt_client import MqttDriver

def testf_data_cb(dev_id, val):
    global data_cb_ok, received
    data_cb_ok = True
    received = val

def testf_err_cb(msg):
    global err_cb_ok
    err_cb_ok = True

def testf_files_cb():
    return "testt.csv", "testt.txt"

class Message:
    def __init__(self, topic, payload):
        self.topic = topic
        self.payload = payload

def run():
    global data_cb_ok, err_cb_ok, received
    data_cb_ok = False
    err_cb_ok = False
    received = 0.0
    
    drv = MqttDriver("localhost", 1883, ["esp32/esp_1"], "esp32/request")
    drv.start(testf_data_cb, testf_err_cb, testf_files_cb)
    
    #Тест получения числа (Должен сработать data_cb)
    data_cb_ok = False
    msg_val = Message("esp32/esp_1", b"42.15")
    drv.client.on_message(None, None, msg_val)
    
    assert data_cb_ok == True, "Числовые данные не распознаны!"
    assert received == 42.15, "Конвертация строки в число float работает неправильно!"
    
    #Тест получения ошибки @E02 (data_cb срабатывать НЕ должен)
    data_cb_ok = False
    err_cb_ok = False
    msg_error = Message("esp32/esp_1", b"@E02")
    drv.client.on_message(None, None, msg_error)
    
    assert data_cb_ok == False, "Код аппаратной ошибки ушел на график как число!"
    assert err_cb_ok == True, "Префикс ошибки '@' проигнорирован!"

if __name__ == "__main__":
    run()