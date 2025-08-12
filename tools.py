# tools.py
def get_weather(city: str, unit: str = "celsius"):
    """
    Lấy thông tin thời tiết của một thành phố.
    city: tên thành phố
    unit: đơn vị nhiệt độ ('celsius' hoặc 'fahrenheit')
    """
    return {"city": city, "temperature": 30, "unit": unit, "condition": "sunny"}


def get_time_in_city(city: str):
    """
    Lấy giờ hiện tại ở một thành phố.
    city: tên thành phố
    """
    return {"city": city, "time": "14:35"}
