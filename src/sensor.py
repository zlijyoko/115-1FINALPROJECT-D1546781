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
    if len(numbers) == 1:              
        return numbers[0]
    mid = len(numbers) // 2
    return total(numbers[:mid]) + total(numbers[mid:])


def average(numbers):
    if not numbers:
        return 0
    return total(numbers) / len(numbers)


if __name__ == "__main__":
    print(parse_payload('{"sid": "D1546781", "temp": 22, "hum": 68}'))
    print(parse_payload("亂碼"))                 
    print(is_over_threshold(70, 70))             
    print(average([60, 70, 80]))                

