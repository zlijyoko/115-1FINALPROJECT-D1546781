import json
import os
import random
import time

import paho.mqtt.client as mqtt

from sensor import (LEVEL_ALERT, classify_humidity, make_record,
                    parse_payload, retry_with_backoff)
from storage import (daily_stats, load_records_csv, save_record_csv,
                     save_stats_json)

STUDENT_ID = os.environ.get("STUDENT_ID", "D1546781")
BROKER_HOST = os.environ.get("MQTT_HOST", "mqtt.clearsky.idv.tw")
BROKER_PORT = int(os.environ.get("MQTT_PORT", "1883"))
# Broker 帳密從環境變數讀取，不寫進程式（避免上傳 GitHub）
MQTT_USER = os.environ.get("MQTT_USER", "")
MQTT_PASSWORD = os.environ.get("MQTT_PASSWORD", "")

TOPIC_BASE = f"{STUDENT_ID}/aita/esp32"
TOPIC_DATA = f"{TOPIC_BASE}/dht11"  # ESP32 -> PC：溫濕度
TOPIC_CONFIG = f"{TOPIC_BASE}/config"  # PC/Dashboard -> ESP32：門檻（retain）
TOPIC_STATUS = f"{TOPIC_BASE}/status"  # ESP32 -> Broker：online/offline（LWT）

DATA_FILE = os.path.join("data", "readings.csv")
SIM_FILE = os.path.join("data", "simulated.csv")
STATS_FILE = os.path.join("data", "daily_stats.json")
DEFAULT_THRESHOLD = 70


def ask_threshold(current):
    while True:
        text = input(f"請輸入濕度警示門檻 (30~90，Enter 沿用 {current}%)：").strip()
        if text == "":
            return current
        try:
            value = int(text)
        except ValueError:
            print("  請輸入整數，例如 70")
            continue
        if 30 <= value <= 90:
            return value
        print("  範圍必須在 30~90 之間")


def show_reading(record):
    mark = "!!" if record["level"] == LEVEL_ALERT else "  "
    print(f"{mark} [{record['time']}] 溫度 {record['temperature']:5.1f}°C  "
          f"濕度 {record['humidity']:5.1f}%  → {record['level']}")


def process_message(raw, threshold, path, last_level=None):
    reading = parse_payload(raw)
    if reading is None:
        print("  ⚠ 讀取失敗或資料無效，略過這一筆")
        return last_level
    level = classify_humidity(reading["h"], threshold)
    record = make_record(reading, level)
    save_record_csv(path, record)
    show_reading(record)
    if level == LEVEL_ALERT and last_level != LEVEL_ALERT:
        print("  >>> 衣櫃濕度超標！請開門通風或更換除濕劑 <<<")
    return level


def connect_broker(threshold, state):
    def on_connect(client, userdata, flags, reason_code, properties=None):
        print(f"已連線 Broker（{reason_code}）")
        client.subscribe([(TOPIC_DATA, 1), (TOPIC_STATUS, 1)])
        client.publish(TOPIC_CONFIG, str(threshold), qos=1, retain=True)

    def on_message(client, userdata, msg):
        if msg.topic == TOPIC_STATUS:
            print(f"裝置狀態：{msg.payload.decode('utf-8', 'replace')}")
            return
        state["level"] = process_message(
            msg.payload, state["threshold"], DATA_FILE, state["level"])

    def try_connect():
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        client.on_connect = on_connect
        client.on_message = on_message
        if MQTT_USER:
            client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
        client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
        return client

    print(f"連線 {BROKER_HOST}:{BROKER_PORT} ...")
    return retry_with_backoff(try_connect, attempts=4, delay=1.0)


def run_monitor(threshold):
    state = {"threshold": threshold, "level": None}
    client = connect_broker(threshold, state)
    if client is None:
        print("無法連線 Broker，請確認 網路與帳密設定正常（環境變數 MQTT_USER / MQTT_PASSWORD）；可改用選單 4 的模擬模式。")
        return
    client.loop_start()
    print("監聽中，按 Ctrl+C 結束")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n已停止監聽")
    finally:
        client.loop_stop()
        client.disconnect()


def make_simulated_payloads(count):
    payloads = []
    humidity = 60.0
    for index in range(count):
        if index % 15 == 14:
            payloads.append(json.dumps({"sid": STUDENT_ID, "err": "read_fail"}))  # 模擬感測器拔除
            continue
        humidity = min(95.0, max(35.0, humidity + random.uniform(-4, 5)))
        payloads.append(json.dumps(
            {"sid": STUDENT_ID, "temp": random.randint(22, 28), "hum": round(humidity)}))
    return payloads


def run_simulation(threshold, count=40):
    level = None
    for payload in make_simulated_payloads(count):
        level = process_message(payload, threshold, SIM_FILE, level)
    print(f"模擬完成，已寫入 {SIM_FILE}")


def show_stats(path):
    records = load_records_csv(path)
    if not records:
        print(f"{path} 還沒有資料，請先執行監聽或模擬。")
        return
    stats = daily_stats(records)
    for day, item in stats.items():
        print(f"{day}  平均 {item['avg']:.1f}%  最高 {item['max']:.1f}%  "
              f"最低 {item['min']:.1f}%  共 {item['count']} 筆")
    if save_stats_json(STATS_FILE, stats):
        print(f"統計已存到 {STATS_FILE}")


def main():
    threshold = DEFAULT_THRESHOLD
    while True:
        print(f"\n=== 衣櫃潮濕預警（學號 {STUDENT_ID}，門檻 {threshold}%）===")
        print("1. 設定濕度門檻")
        print("2. 開始即時監聽（需要 Broker 與 ESP32）")
        print("3. 查看每日統計（即時資料）")
        print("4. 模擬資料測試（不需硬體）")
        print("5. 查看每日統計（模擬資料）")
        print("0. 離開")
        choice = input("請選擇：").strip()
        if choice == "1":
            threshold = ask_threshold(threshold)
        elif choice == "2":
            run_monitor(threshold)
        elif choice == "3":
            show_stats(DATA_FILE)
        elif choice == "4":
            run_simulation(threshold)
        elif choice == "5":
            show_stats(SIM_FILE)
        elif choice == "0":
            print("再見")
            break
        else:
            print("無效的選項")


if __name__ == "__main__":
    main()

