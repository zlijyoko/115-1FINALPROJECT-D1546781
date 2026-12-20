import json
import time

LEVEL_NORMAL = "正常"
LEVEL_WARNING = "注意"
LEVEL_ALERT = "過濕警示"


def parse_payload(raw):
    try:
        if isinstance(raw, (bytes, bytearray)):
            raw = raw.decode("utf-8")
        data = json.loads(raw)
        if not isinstance(data, dict) or "err" in data:
            return None  # ESP32 回報讀取失敗
        # 支援 {"temp":..,"hum":..}（本專案）與簡寫 {"t":..,"h":..}
        temperature = float(data["temp"] if "temp" in data else data["t"])
        humidity = float(data["hum"] if "hum" in data else data["h"])
    except (ValueError, KeyError, TypeError, UnicodeDecodeError):
        return None
    if not (0.0 <= humidity <= 100.0) or not (-40.0 <= temperature <= 80.0):
        return None  # DHT11 量測範圍之外，視為雜訊
    return {"t": temperature, "h": humidity}


def classify_humidity(humidity, threshold):
    if humidity >= threshold:
        return LEVEL_ALERT
    if humidity > threshold - 10:
        return LEVEL_WARNING
    return LEVEL_NORMAL


def make_record(reading, level):
    return {
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "temperature": reading["t"],
        "humidity": reading["h"],
        "level": level,
    }


def retry_with_backoff(action, attempts=5, delay=1.0, max_delay=30.0):
    if attempts <= 0:  
        return None
    try:
        return action()
    except Exception as error:  
        print(f"  失敗：{error}；{delay:.0f} 秒後重試（剩 {attempts - 1} 次）")
        time.sleep(delay)
        return retry_with_backoff(action, attempts - 1, min(delay * 2, max_delay), max_delay)
