import time

import httpx
from pydantic import TypeAdapter

from models import Holiday


URL_TEMPLATE = "https://date.nager.at/api/v3/PublicHolidays/{year}/{country_code}"

YEAR = 2026
COUNTRY_CODE = "US"  # NOTE: "IN" returns 204 (no data) for this API — not all
                      # countries are fully covered. US/DE/AT/GB are safe picks.

holiday_list_adapter = TypeAdapter(list[Holiday])


def get_holidays() -> list[Holiday]:
    url = URL_TEMPLATE.format(year=YEAR, country_code=COUNTRY_CODE)

    with httpx.Client(timeout=10.0) as client:
        response = client.get(url)

        response.raise_for_status()

        # 204 No Content is a VALID response meaning "no holidays found" —
        # not an error. response.json() would crash on an empty body, so
        # handle it explicitly before parsing.
        if response.status_code == 204 or not response.text:
            return []

        holidays = holiday_list_adapter.validate_python(response.json())

        return holidays


def test_404() -> None:
    # bad country code -> Nager.Date returns 404
    wrong_url = URL_TEMPLATE.format(year=YEAR, country_code="ZZ")

    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(wrong_url)

            response.raise_for_status()

    except httpx.HTTPStatusError as exc:
        print("\n--- 404 TEST ---")
        print("Status code:", exc.response.status_code)
        print("404 handled successfully.")


def test_timeout() -> None:
    url = URL_TEMPLATE.format(year=YEAR, country_code=COUNTRY_CODE)

    try:
        with httpx.Client(timeout=0.001) as client:  # 1ms — impossible to beat
            response = client.get(url)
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
    failing_url = "http://127.0.0.1:9999/nope"

    print("\n--- RETRY TEST ---")

    request_with_retry(failing_url, max_retries=3)


def main() -> None:
    print("===================================")
    print("     TASK 1.1 - HOLIDAYS API")
    print("===================================")

    print("\n--- HOLIDAYS API ---")

    try:
        holidays = get_holidays()

        print(f"Found {len(holidays)} holidays for {COUNTRY_CODE} in {YEAR}")

        for h in holidays[:5]:
            print(f"{h.date} — {h.local_name} ({h.name})")

    except httpx.TimeoutException:
        print("Holidays API request timed out.")

    except httpx.HTTPError as exc:
        print("Holidays API request failed:", exc)

    test_404()
    test_timeout()
    test_retry()


if __name__ == "__main__":
    main()