import csv
import json
import os

FIELDS = ["time", "temperature", "humidity", "level"]


def save_record_csv(path, record):
    try:
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        is_new = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            if is_new:
                writer.writeheader()
            writer.writerow(record)
        return True
    except OSError as error:
        print(f"寫入 {path} 失敗：{error}")
        return False


def load_records_csv(path):
    records = []
    try:
        with open(path, newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                try:
                    row["temperature"] = float(row["temperature"])
                    row["humidity"] = float(row["humidity"])
                    records.append(row)
                except (ValueError, KeyError, TypeError):
                    continue  # 跳過壞掉的那一列，其他列照常處理
    except OSError:
        pass
    return records


def daily_stats(records):
    grouped = {}
    for record in records:
        day = record["time"][:10]
        grouped.setdefault(day, []).append(record["humidity"])
    stats = {}
    for day, values in sorted(grouped.items()):
        stats[day] = {
            "avg": sum(values) / len(values),
            "max": max(values),
            "min": min(values),
            "count": len(values),
        }
    return stats


def save_stats_json(path, stats):
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(stats, file, ensure_ascii=False, indent=2)
        return True
    except (OSError, TypeError) as error:
        print(f"寫入 {path} 失敗：{error}")
        return False
