import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_create_user_returns_201():
    client = APIClient()
    payload = {
        "username": "jaysabhaya",
        "email": "jaysabhaya99@gmail.com",
        "password": "supersecret123",
    }

    response = client.post(reverse("users:create-user"), payload)

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["username"] == payload["username"]
