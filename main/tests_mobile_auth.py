from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient


class MobileTokenTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_superuser(
            username='mobile-owner', password='test-pass-only', email='owner@example.test'
        )
        self.client = APIClient()

    def test_token_login_create_logout_and_revocation(self):
        response = self.client.post('/api/v1/auth/token/', {
            'username': 'mobile-owner', 'password': 'test-pass-only'
        }, format='json')
        self.assertEqual(response.status_code, 200)
        token = response.data['token']
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token)
        response = self.client.post('/api/v1/projects/', {
            'title': 'Mobile project', 'description': 'Created from API',
            'tech_stack': 'Flutter', 'project_url': 'https://example.com',
            'project_image_url': ''
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.client.post('/api/v1/auth/logout/').status_code, 204)
        self.assertFalse(Token.objects.filter(key=token).exists())
        self.assertEqual(self.client.post('/api/v1/projects/', {}, format='json').status_code, 401)

    def test_public_read_and_unauthenticated_write(self):
        self.assertEqual(self.client.get('/api/v1/projects/').status_code, 200)
        self.assertEqual(self.client.post('/api/v1/projects/', {}, format='json').status_code, 401)
        self.assertEqual(self.client.post('/api/v1/auth/logout/').status_code, 401)

    def test_regular_user_cannot_create_projects(self):
        user = get_user_model().objects.create_user(username='reader', password='reader-pass')
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token.key)
        self.assertEqual(self.client.post('/api/v1/projects/', {}, format='json').status_code, 403)

    def test_local_cors_preflight_accepts_authorization(self):
        response = self.client.options('/api/v1/projects/',
            HTTP_ORIGIN='http://localhost:12345',
            HTTP_ACCESS_CONTROL_REQUEST_METHOD='POST',
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS='authorization,content-type')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['access-control-allow-origin'], '*')
