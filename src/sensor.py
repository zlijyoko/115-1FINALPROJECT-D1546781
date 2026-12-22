import json


def parse_payload(text):
    try:
        data = json.loads(text)
        return {"sid": data["sid"], "temp": float(data["temp"]), "hum": float(data["hum"])}
    except (ValueError, KeyError, TypeError):
        return None


def is_over_threshold(hum, threshold):
    return hum >= threshold


def total(numbers):
    if not numbers:           
        return 0
    return numbers[0] + total(numbers[1:])


def average(numbers):
    if not numbers:
        return 0
    return total(numbers) / len(numbers)
