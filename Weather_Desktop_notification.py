import requests
from plyer import notification


GEOCODING_URL = (
    "https://geocoding-api.open-meteo.com/v1/search"
)

WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast"
)


WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    97: "Heavy thunderstorm",
    99: "Thunderstorm with heavy hail"
}


def get_coordinates(city):
    params = {
        "name": city,
        "count": 1,
        "language": "en"
    }

    response = requests.get(
        GEOCODING_URL,
        params=params,
        timeout=10
    )
    response.raise_for_status()

    data = response.json()
    results = data.get("results", [])

    if not results:
        raise ValueError(
            f"No location found for '{city}'."
        )

    location = results[0]

    return (
        location["latitude"],
        location["longitude"],
        location["name"],
        location.get("country", "")
    )


def get_weather(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "apparent_temperature,"
            "relative_humidity_2m,"
            "wind_speed_10m,"
            "weather_code"
        ),
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "timezone": "auto"
    }

    response = requests.get(
        WEATHER_URL,
        params=params,
        timeout=10
    )
    response.raise_for_status()

    data = response.json()
    current = data.get("current")

    if not current:
        raise ValueError(
            "Current weather data is unavailable."
        )

    return current


def main():
    city = input("Enter city name: ").strip()

    if not city:
        print("Please enter a city name.")
        return

    try:
        latitude, longitude, name, country = (
            get_coordinates(city)
        )

        weather = get_weather(latitude, longitude)

        temperature = weather["temperature_2m"]
        feels_like = weather["apparent_temperature"]
        humidity = weather["relative_humidity_2m"]
        wind_speed = weather["wind_speed_10m"]
        weather_code = int(weather["weather_code"])

        condition = WEATHER_CODES.get(
            weather_code,
            "Unknown conditions"
        )

        location = (
            f"{name}, {country}" if country else name
        )

        weather_info = (
            f"{condition} | "
            f"{temperature:.1f}°C | "
            f"Feels like {feels_like:.1f}°C | "
            f"Humidity {humidity}% | "
            f"Wind {wind_speed:.1f} km/h"
        )

        print(f"\nWeather in {location}")
        print(f"Condition: {condition}")
        print(f"Temperature: {temperature:.1f}°C")
        print(f"Feels like: {feels_like:.1f}°C")
        print(f"Humidity: {humidity}%")
        print(f"Wind speed: {wind_speed:.1f} km/h")

        try:
            notification.notify(
                title=f"Weather in {name}",
                message=weather_info,
                app_name="Weather Notifier",
                timeout=10
            )

            print("\nDesktop notification requested.")

        except Exception as error:
            print(
                "\nCould not display desktop notification:",
                error
            )

    except requests.exceptions.Timeout:
        print("The request timed out. Please try again.")

    except requests.exceptions.RequestException as error:
        print("Unable to retrieve weather data:", error)

    except (KeyError, TypeError, ValueError) as error:
        print("Unable to process weather information:", error)


if __name__ == "__main__":
    main()