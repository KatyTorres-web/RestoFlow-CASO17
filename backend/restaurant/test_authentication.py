from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.utils import timezone

from rest_framework.test import APIClient

from .models import IntentoAutenticacion


@override_settings(
    LOGIN_MAX_ATTEMPTS=3,
    LOGIN_LOCKOUT_SECONDS=60
)
class LoginSeguroTests(TestCase):

    def setUp(self):
        cache.clear()

        self.client = APIClient()
        self.url = '/api/auth/login/'

        self.username = 'usuario_prueba'
        self.password = 'ClavePrueba2026!'

        get_user_model().objects.create_user(
            username=self.username,
            password=self.password
        )

    def tearDown(self):
        cache.clear()

    def login(self, password):
        return self.client.post(
            self.url,
            {
                'username': self.username,
                'password': password
            },
            format='json'
        )

    def test_login_correcto(self):
        response = self.login(self.password)

        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_tres_intentos_fallidos(self):
        for _ in range(3):
            response = self.login('incorrecta')

            self.assertEqual(
                response.status_code,
                401
            )

        intento = IntentoAutenticacion.objects.get()

        self.assertEqual(
            intento.intentos_fallidos,
            3
        )

        self.assertGreater(
            intento.bloqueado_hasta,
            timezone.now()
        )

    def test_cuarto_intento_bloqueado(self):
        for _ in range(3):
            self.login('incorrecta')

        response = self.login(self.password)

        self.assertEqual(response.status_code, 429)

        self.assertIn(
            'Retry-After',
            response.headers
        )

        espera = int(
            response.headers['Retry-After']
        )

        self.assertGreater(espera, 0)
        self.assertLessEqual(espera, 60)

    def test_acceso_despues_del_bloqueo(self):
        for _ in range(3):
            self.login('incorrecta')

        IntentoAutenticacion.objects.update(
            bloqueado_hasta=(
                timezone.now()
                - timedelta(seconds=1)
            )
        )

        response = self.login(self.password)

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            IntentoAutenticacion.objects.exists()
        )

    def test_login_correcto_reinicia_contador(self):
        self.login('incorrecta')
        self.login('incorrecta')

        response = self.login(self.password)

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            IntentoAutenticacion.objects.exists()
        )

        response = self.login('incorrecta')

        self.assertEqual(response.status_code, 401)

        intento = IntentoAutenticacion.objects.get()

        self.assertEqual(
            intento.intentos_fallidos,
            1
        )