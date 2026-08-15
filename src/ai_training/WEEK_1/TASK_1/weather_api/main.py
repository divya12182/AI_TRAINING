import time

import httpx

from models import CurrentWeatherResponse


URL = "https://api.open-meteo.com/v1/forecast"

params = {
    "latitude": 52.52,
    "longitude": 13.41,
    "current": "temperature_2m",
}


def get_weather() -> CurrentWeatherResponse:
    with httpx.Client(timeout=10.0) as client:
        response = client.get(URL, params=params)

        response.raise_for_status()

        weather = CurrentWeatherResponse.model_validate(response.json())

        return weather


def test_404() -> None:
    wrong_url = (
        "https://api.open-meteo.com/"
        "v1/this-url-does-not-exist"
    )

    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(wrong_url)

            response.raise_for_status()

    except httpx.HTTPStatusError as exc:
        print("\n--- 404 TEST ---")
        print("Status code:", exc.response.status_code)
        print("404 handled successfully.")


def test_timeout() -> None:
    # Force a real timeout against a host we already know is reachable
    # (Open-Meteo), instead of relying on a third-party slow endpoint.
    try:
        with httpx.Client(timeout=0.001) as client:  # 1ms — impossible to beat
            response = client.get(URL, params=params)
            response.raise_for_status()

    except httpx.TimeoutException:
        print("\n--- TIMEOUT TEST ---")
        print("Request timed out.")
        print("Timeout handled successfully.")


def request_with_retry(url: str, max_retries: int = 3) -> None:
    for attempt in range(max_retries + 1):
        try:
            print(f"\nAttempt {attempt + 1}")

            with httpx.Client(timeout=5.0) as client:
                response = client.get(url)

            response.raise_for_status()

            print("Request successful.")
            return

        except httpx.HTTPError as exc:
            print("Request failed:", exc)

            if attempt == max_retries:
                print("No more retries.")
                return

            wait_time = 2**attempt
            print(f"Waiting {wait_time} seconds...")
            time.sleep(wait_time)


def test_retry() -> None:
    # nothing listening on this port -> guaranteed connection failure
    failing_url = "http://127.0.0.1:9999/nope"

    print("\n--- RETRY TEST ---")

    request_with_retry(failing_url, max_retries=3)


def main() -> None:
    print("===================================")
    print("      TASK 1.1 - WEATHER API")
    print("===================================")

    print("\n--- WEATHER API ---")

    try:
        weather = get_weather()

        print("Latitude:", weather.latitude)
        print("Longitude:", weather.longitude)
        print("Timezone:", weather.timezone)
        print(
            "Current temperature:",
            weather.current.temperature_2m,
            weather.current_units.temperature_2m,
        )

    except httpx.TimeoutException:
        print("Weather API request timed out.")

    except httpx.HTTPError as exc:
        print("Weather API request failed:", exc)

    test_404()
    test_timeout()
    test_retry()


if __name__ == "__main__":
    main()