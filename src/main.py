"""main.py：電腦端程式。訂閱 ESP32 的溫濕度，顯示、判斷超標、存成 CSV。

執行前請先設定環境變數 MQTT_USER、MQTT_PASSWORD（不要寫在程式裡，也不要上傳 GitHub）。
"""
import csv
import os
from datetime import datetime

import paho.mqtt.client as mqtt

from sensor import parse_payload, is_over_threshold, average

BROKER = "mqtt.clearsky.idv.tw"
PORT = 1883
STUDENT_ID = "D1546781"
TOPIC = f"{STUDENT_ID}/aita/esp32/dht11"
CSV_FILE = "records.csv"
DEFAULT_THRESHOLD = 75

records = []          # 收到的資料（list，每筆是 dict）


def save_record(row):
    """把一筆資料附加寫進 CSV；寫檔失敗只印錯誤，不讓程式當掉。"""
    try:
        is_new = not os.path.exists(CSV_FILE)
        with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["time", "temp", "hum", "alarm"])
            if is_new:
                writer.writeheader()
            writer.writerow(row)
    except OSError as e:
        print(f"寫檔失敗：{e}")


def make_on_message(threshold):
    """建立收到訊息時的處理函式（把門檻帶進去）。"""
    def on_message(client, userdata, msg):
        data = parse_payload(msg.payload.decode(errors="ignore"))
        if data is None:
            print("收到無法解析的資料，略過")
            return
        alarm = is_over_threshold(data["hum"], threshold)
        row = {"time": datetime.now().strftime("%H:%M:%S"),
               "temp": data["temp"], "hum": data["hum"], "alarm": alarm}
        records.append(row)
        save_record(row)
        status = "⚠ 濕度超標！" if alarm else "正常"
        print(f"[{row['time']}] 溫度 {data['temp']}°C　濕度 {data['hum']}%　{status}")
    return on_message


def main():
    """輸入門檻、連線、訂閱，直到按 Ctrl+C 結束並印出統計。"""
    text = input(f"請輸入濕度門檻（直接按 Enter 用 {DEFAULT_THRESHOLD}）：").strip()
    try:
        threshold = float(text) if text else DEFAULT_THRESHOLD
    except ValueError:
        print("輸入不是數字，改用預設值")
        threshold = DEFAULT_THRESHOLD

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(os.environ.get("MQTT_USER"), os.environ.get("MQTT_PASSWORD"))
    client.on_message = make_on_message(threshold)
    try:
        client.connect(BROKER, PORT, keepalive=60)
    except OSError as e:
        print(f"連線失敗：{e}")
        return
    client.subscribe(TOPIC, qos=0)
    print(f"已訂閱 {TOPIC}，門檻 {threshold}%，按 Ctrl+C 結束")

    try:
        client.loop_forever()
    except KeyboardInterrupt:
        client.disconnect()

    hums = [r["hum"] for r in records]
    over = sum(1 for r in records if r["alarm"])
    print(f"\n共收到 {len(records)} 筆，平均濕度 {average(hums):.1f}%，超標 {over} 次，已存到 {CSV_FILE}")


if __name__ == "__main__":
    main()
