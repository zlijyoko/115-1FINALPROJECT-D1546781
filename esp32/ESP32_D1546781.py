import network
import time
import dht
import wifi_config as cfg
from machine import Pin, PWM
from umqtt.simple import MQTTClient

STUDENT_ID = cfg.STUDENT_ID
TOPIC = f"{STUDENT_ID}/aita/esp32/dht11".encode()

DHT_PIN = 4
BUZZER_PIN = 25

HUM_ALARM = 65
INTERVAL = 3


dht_sensor = dht.DHT11(Pin(DHT_PIN))

buzzer = PWM(Pin(BUZZER_PIN))
buzzer.duty(0)

def beep(freq=1000, sec=0.3):
    buzzer.freq(freq)
    buzzer.duty(512)
    time.sleep(sec)
    buzzer.duty(0)

def alarm():
    for _ in range(3):
        beep(1000, 0.2)
        time.sleep(0.1)

def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(cfg.WIFI_SSID, cfg.WIFI_PASSWORD)
        while not wlan.isconnected():
            time.sleep(0.5)
    return wlan

def connect_mqtt():
    c = MQTTClient(
        client_id=STUDENT_ID,
        server=cfg.BROKER_HOST,
        port=cfg.BROKER_PORT,
        user=cfg.MQTT_USER,
        password=cfg.MQTT_PASSWORD,
        keepalive=60
    )
    c.connect()
    print("MQTT 已連線！")
    return c

wlan = connect_wifi()
client = connect_mqtt()
beep(1500, 0.15)


while True:
    try:
        dht_sensor.measure()
        temp_val = dht_sensor.temperature()
        hum_val = dht_sensor.humidity()
    except OSError as e:
        print("DHT 讀取失敗:", e)
        time.sleep(INTERVAL)
        continue

    try:
        msg = '{"sid": "%s", "temp": %s, "hum": %s}' % (STUDENT_ID, temp_val, hum_val)
        client.publish(TOPIC, msg)
        print("已發送:", msg)
    except OSError as e:
        print("MQTT 異常，重連中:", e)
        try:
            wlan = connect_wifi()
            client = connect_mqtt()
        except Exception as e2:
            print("重連失敗:", e2)

    if hum_val >= HUM_ALARM:
        alarm()

    time.sleep(INTERVAL)