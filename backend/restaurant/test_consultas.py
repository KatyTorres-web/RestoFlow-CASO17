from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Categoria, Mesa, Plato


class ConsultasAPITests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_superuser(
            username='admin_consultas',
            password='PruebaConsultas2026!',
        )
        self.client = APIClient()
        self.client.force_authenticate(user=user)

        categoria = Categoria.objects.create(nombre='Principales')
        Plato.objects.create(
            categoria=categoria, nombre='Lomo saltado',
            precio=Decimal('32.00'), disponible=True,
        )
        Plato.objects.create(
            categoria=categoria, nombre='Trucha frita',
            precio=Decimal('30.00'), disponible=True,
        )
        Plato.objects.create(
            categoria=categoria, nombre='Ají de gallina',
            precio=Decimal('28.00'), disponible=False,
        )
        Mesa.objects.create(numero=1, capacidad=4)

    def test_filtrar_platos_disponibles(self):
        response = self.client.get('/api/platos/', {'disponible': 'true'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)
        self.assertTrue(all(plato['disponible'] for plato in response.data))

    def test_buscar_plato(self):
        response = self.client.get('/api/platos/', {'search': 'lomo'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual([plato['nombre'] for plato in response.data], ['Lomo saltado'])

    def test_filtrar_rango_precio(self):
        response = self.client.get('/api/platos/', {'precio_min': '30', 'precio_max': '35'})

        self.assertEqual(response.status_code, 200)
        precios = [Decimal(plato['precio']) for plato in response.data]
        self.assertCountEqual(precios, [Decimal('30.00'), Decimal('32.00')])

    def test_ordenar_precio_descendente(self):
        response = self.client.get('/api/platos/', {'ordering': '-precio'})

        self.assertEqual(response.status_code, 200)
        precios = [Decimal(plato['precio']) for plato in response.data]
        self.assertEqual(precios, [Decimal('32.00'), Decimal('30.00'), Decimal('28.00')])

    def test_listado_sin_paginacion(self):
        response = self.client.get('/api/platos/')

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.data, list)
        self.assertEqual(len(response.data), 3)

    def test_listado_paginado(self):
        response = self.client.get('/api/platos/', {'page': 1, 'page_size': 2})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 3)
        self.assertEqual(len(response.data['results']), 2)
        self.assertIsNone(response.data['previous'])
        self.assertIsNotNone(response.data['next'])

        segunda = self.client.get(response.data['next'])
        self.assertEqual(segunda.status_code, 200)
        self.assertEqual(len(segunda.data['results']), 1)
        self.assertIsNone(segunda.data['next'])
        self.assertIsNotNone(segunda.data['previous'])

        primera = self.client.get(segunda.data['previous'])
        self.assertEqual(primera.status_code, 200)
        self.assertEqual(primera.data['results'], response.data['results'])

    def test_filtrar_mesas_libres(self):
        response = self.client.get('/api/mesas/', {'estado': 'LIBRE'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual([mesa['estado'] for mesa in response.data], ['LIBRE'])
