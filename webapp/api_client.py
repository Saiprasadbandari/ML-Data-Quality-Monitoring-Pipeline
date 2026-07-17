"""Functions used by Streamlit to communicate with the FastAPI service."""

from typing import Any

import requests

from config import API_URL


class APIError(Exception):
    """Raised when communication with FastAPI fails."""


def _extract_error_detail(response: requests.Response) -> str:
    """Return a readable error message from an API response."""

    try:
        payload = response.json()

        if isinstance(payload, dict):
            return str(payload.get("detail", payload))
    except ValueError:
        pass

    return response.text or f"HTTP {response.status_code}"


def health() -> dict[str, Any]:
    """Check whether the FastAPI service is running."""

    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=5,
        )
    except requests.RequestException as exc:
        raise APIError(
            f"Could not connect to FastAPI: {exc}"
        ) from exc

    if not response.ok:
        detail = _extract_error_detail(response)
        raise APIError(f"Health check failed: {detail}")

    return response.json()


def predict(
    features: list[dict[str, Any]],
    source: str = "webapp",
) -> dict[str, Any]:
    """Send one or several houses to the prediction API."""

    if source not in {"webapp", "scheduled"}:
        raise ValueError(
            "source must be either 'webapp' or 'scheduled'"
        )

    try:
        response = requests.post(
            f"{API_URL}/predict",
            json={
                "features": features,
                "source": source,
            },
            timeout=30,
        )
    except requests.RequestException as exc:
        raise APIError(
            f"Could not connect to FastAPI: {exc}"
        ) from exc

    if not response.ok:
        detail = _extract_error_detail(response)
        raise APIError(f"Prediction failed: {detail}")

    return response.json()


def get_past_predictions(
    source: str = "all",
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    """Retrieve previous predictions from the FastAPI service."""

    if source not in {"all", "webapp", "scheduled"}:
        raise ValueError(
            "source must be 'all', 'webapp', or 'scheduled'"
        )

    if not 1 <= limit <= 1000:
        raise ValueError("limit must be between 1 and 1000")

    params: dict[str, Any] = {
        "source": source,
        "limit": limit,
    }

    if start_date:
        params["start_date"] = start_date

    if end_date:
        params["end_date"] = end_date

    try:
        response = requests.get(
            f"{API_URL}/past-predictions",
            params=params,
            timeout=30,
        )
    except requests.RequestException as exc:
        raise APIError(
            f"Could not connect to FastAPI: {exc}"
        ) from exc

    if not response.ok:
        detail = _extract_error_detail(response)
        raise APIError(
            f"Failed to retrieve predictions: {detail}"
        )

    data = response.json()

    if not isinstance(data, list):
        raise APIError(
            "Unexpected API response: expected a list of predictions"
        )

    return data
