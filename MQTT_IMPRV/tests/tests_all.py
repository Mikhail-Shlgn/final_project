import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_db
import test_err
import test_mqtt
import test_main

if __name__ == "__main__":
    try:
        test_db.run()
        test_err.run()
        test_mqtt.run()
        test_main.run()
    except AssertionError as e:
        print(f"Ошибка: {e}")
