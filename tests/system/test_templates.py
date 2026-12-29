from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient


def test_privacy_policy_and_terms_pages_branded_for_barvala_baval():
    client = APIClient()

    for route_name in ("privacy-policy", "terms-and-conditions"):
        response = client.get(reverse(route_name))
        assert response.status_code == status.HTTP_200_OK
        html = response.content.decode("utf-8")
        assert "Barvala Baval Parivar" in html
        assert "sabhaya" not in html.lower()
        assert "kathiriya" not in html.lower()
