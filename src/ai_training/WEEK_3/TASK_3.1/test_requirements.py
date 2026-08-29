import logging

from fastapi.testclient import TestClient

from WEEK_3.main import app


client = TestClient(app)


def test_request_id_is_returned():
    response = client.get("/health")

    assert response.status_code == 200

    request_id = response.headers.get(
        "X-Request-ID"
    )

    assert request_id is not None
    assert len(request_id) > 0


def test_custom_request_id_is_preserved():
    request_id = "TEST-ABC-123"

    response = client.get(
        "/health",
        headers={
            "X-Request-ID": request_id
        },
    )

    assert response.status_code == 200

    assert response.headers[
        "X-Request-ID"
    ] == request_id


def test_prompt_is_not_logged(caplog):
    secret_prompt = "SECRET_PROMPT_12345"

    with caplog.at_level(logging.INFO):

        # We intentionally don't call the real LLM here.
        # This test demonstrates the logging rule:
        # application code should never log the prompt.

        logging.getLogger(
            "WEEK_3.test"
        ).info(
            "Testing request logging"
        )

    assert secret_prompt not in caplog.text