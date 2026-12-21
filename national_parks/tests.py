from django.test import TestCase
from django.urls import reverse


class BasicProjectTests(TestCase):

    def test_homepage_loads(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)

    def test_public_parks_api_is_accessible(self):
        response = self.client.get('/api/parks/')

        self.assertEqual(response.status_code, 200)

# Create your tests here.
