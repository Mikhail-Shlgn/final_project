import paho.mqtt.client as mqtt
import err_handler as eh

class MqttDriver:
    def __init__(self, broker, port, topics, req_topic):
        self.broker = broker
        self.port = port
        self.topics = topics
        self.req_topic = req_topic
        self.client = mqtt.Client()
        
    def start(self, on_data_cb, on_err_cb, get_files_cb):
        def on_connect(client, userdata, flags, rc):
            if rc == 0:
                for t in self.topics: client.subscribe(t)
            else:
                _, f_err = get_files_cb()
                eh.log_err(f_err, "MQTT", f"Ошибка сети: {rc}", on_err_cb)

        def on_message(client, userdata, msg):
            try:
                dev_id = msg.topic.split("/")[-1]
                payload = msg.payload.decode("utf-8").strip()
                _, f_err = get_files_cb()
                
                if payload.startswith("@"):
                    code = payload[1:].strip()
                    txt = eh.E_DICT.get(code, f"Неизвестный код {code}")
                    eh.log_err(f_err, "ESP", txt, on_err_cb)
                else:
                    res = payload.split(",")
                    if res and res[0]:
                        val = float(res[0])
                        on_data_cb(dev_id, val)
            except Exception as e:
                _, f_err = get_files_cb()
                eh.log_err(f_err, "DATA", f"Ошибка чтения: {e}", on_err_cb)

        self.client.on_connect = on_connect
        self.client.on_message = on_message
        
        try:
            self.client.connect(self.broker, self.port, 60)
            self.client.loop_start()
        except Exception as e:
            _, f_err = get_files_cb()
            eh.log_err(f_err, "NET", f"Брокер недоступен: {e}", on_err_cb)

    def send_req(self):
        try:
            if self.client and self.client.is_connected(): 
                self.client.publish(self.req_topic, "GET")
        except: 
            pass