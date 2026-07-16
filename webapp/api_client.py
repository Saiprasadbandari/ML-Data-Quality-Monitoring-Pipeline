import requests

from config import API_URL


def health():
    response = requests.get(f"{API_URL}/health")
    return response.json()


def predict(data):
    response = requests.post(
        f"{API_URL}/predict",
        json=data,
    )
    return response.json()


def past_predictions():
    response = requests.get(f"{API_URL}/past-predictions")
    return response.json()