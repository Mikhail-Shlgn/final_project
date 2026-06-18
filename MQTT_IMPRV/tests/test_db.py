import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import db

T_CSV = "tttest_db.csv"

def run():
    if os.path.exists(T_CSV): os.remove(T_CSV)
        
    #Тест создания нового файла
    db.save(T_CSV, "esp_1", 23.5, True)
    with open(T_CSV, "r", encoding="utf-8-sig") as f:
        lines = f.readlines()
        
    assert "Дата,Время,Устройство,Значение,Статус\n" == lines[0], "Заголовок CSV не создан или записан некорректно!"
    assert "esp_1,23.5,True" in lines[1], "Данные строки записаны некорректно!"
    
    #Тест добавления данных (без дублирования шапки)
    db.save(T_CSV, "esp_2", 0.0, False)
    with open(T_CSV, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    assert len(lines) == 3, "Строка не добавлена в файл!"
    assert "Дата,Время,Устройство,Значение,Статус\n" != lines[2], "Заголовок таблицы продублирован!"
    assert "esp_2,0.0,False" in lines[2], "Данные строки записаны некорректно!"
    
    if os.path.exists(T_CSV): os.remove(T_CSV)

if __name__ == "__main__":
    run()
