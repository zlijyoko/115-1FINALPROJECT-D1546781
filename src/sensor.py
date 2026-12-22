import json


def parse_payload(text):
    """把 ESP32 傳來的 JSON 字串轉成 dict。

    參數：text，例如 '{"sid": "D1546781", "temp": 22, "hum": 68}'
    回傳：dict；格式錯誤或缺欄位時回傳 None。
    """
    try:
        data = json.loads(text)
        return {"sid": data["sid"], "temp": float(data["temp"]), "hum": float(data["hum"])}
    except (ValueError, KeyError, TypeError):
        return None


def is_over_threshold(hum, threshold):
    """濕度是否達到警報門檻。回傳 True / False。"""
    return hum >= threshold


def total(numbers):
    """用遞迴加總串列（每次對半切，遞迴深度約 log2(n)，筆數多也不會爆）。

    終止條件：串列為空回傳 0；只剩一筆就直接回傳它。
    """
    if not numbers:                      # 終止條件 1：空串列
        return 0
    if len(numbers) == 1:                # 終止條件 2：只剩一筆
        return numbers[0]
    mid = len(numbers) // 2
    return total(numbers[:mid]) + total(numbers[mid:])


def average(numbers):
    """平均值（內部用遞迴 total）；空串列回傳 0。"""
    if not numbers:
        return 0
    return total(numbers) / len(numbers)


if __name__ == "__main__":
    # 直接執行本檔 = 簡單自我測試
    print(parse_payload('{"sid": "D1546781", "temp": 22, "hum": 68}'))
    print(parse_payload("亂碼"))                 # None
    print(is_over_threshold(70, 70))             # True
    print(average([60, 70, 80]))                 # 70.0

