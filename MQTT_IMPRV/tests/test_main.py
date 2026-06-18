import os
import sys

def run():
    points = {"esp_1": {"times": [], "vals": [], "is_real": []}}
    current_data = {}
    dev = "esp_1"
    
    #Тест таймаута при первом запуске (база пуста)
    if dev in current_data:
        val = current_data[dev]
        real = True
    else:
        val = points[dev]["vals"][-1] if points[dev]["vals"] else 0.0
        real = False
    points[dev]["vals"].append(val)
    points[dev]["is_real"].append(real)
    
    assert points["esp_1"]["vals"][-1] == 0.0, "При первом старте системы начальное значение должно быть 0.0!"
    assert points["esp_1"]["is_real"][-1] == False, "Флаг статуса неправильно определен как True!"
    
    #Тест удержания значения при потере сигнала
    points["esp_1"]["vals"].append(55.5)
    points["esp_1"]["is_real"].append(True)
    
    if dev in current_data:
        val = current_data[dev]
        real = True
    else:
        val = points[dev]["vals"][-1] if points[dev]["vals"] else 0.0
        real = False
    points[dev]["vals"].append(val)
    
    assert points["esp_1"]["vals"][-1] == 55.5, "Последняя известная точка не продублирована!"

if __name__ == "__main__":
    run()
