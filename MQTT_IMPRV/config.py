BROKER = "localhost"
PORT = 1883

MAX_PTS = 50
TIMEOUT_MS = 1000  

REQ_TOPIC = "esp32/request"
DEVS = ["esp_1", "esp_2"]
TOPICS = [f"esp32/{d}" for d in DEVS]
