from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User

from rest_framework.test import APIClient

from .models import (
    Mesa,
    Categoria,
    Plato,
    Turno,
    Atencion,
    Comanda,
    Detalle,
    Pago
)


class PagoVueltoTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_superuser(
            username='admin_pagos',
            password='PruebaLocal2026!'
        )

        self.client = APIClient()

        self.client.force_authenticate(
            user=self.user
        )

        self.mesa = Mesa.objects.create(
            numero=1,
            capacidad=4
        )

        categoria = Categoria.objects.create(
            nombre='Principales'
        )

        plato = Plato.objects.create(
            categoria=categoria,
            nombre='Lomo saltado',
            precio=Decimal('32.00')
        )

        self.turno = Turno.objects.create(
            usuario=self.user,
            saldo_inicial=Decimal('100.00')
        )

        self.atencion = Atencion.objects.create(
            mesa=self.mesa,
            turno=self.turno,
            usuario=self.user,
            comensales=2,
            estado='POR_COBRAR'
        )

        comanda = Comanda.objects.create(
            atencion=self.atencion,
            usuario=self.user
        )

        Detalle.objects.create(
            comanda=comanda,
            plato=plato,
            nombre=plato.nombre,
            precio=plato.precio,
            cantidad=2,
            estado='LISTO'
        )

        self.url = (
            f'/api/atenciones/'
            f'{self.atencion.id}/pagar/'
        )

    def pagar(self, monto, metodo='EFECTIVO'):

        return self.client.post(
            self.url,
            {
                'monto': monto,
                'metodo': metodo
            },
            format='json'
        )

    def test_pago_efectivo_con_vuelto(self):

        response = self.pagar('100.00')

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data['vuelto'],
            '36.00'
        )

        self.assertEqual(
            response.data['monto_aplicado'],
            '64.00'
        )

        pago = Pago.objects.get(
            atencion=self.atencion
        )

        self.assertEqual(
            pago.monto,
            Decimal('64.00')
        )

        self.atencion.refresh_from_db()

        self.assertEqual(
            self.atencion.estado,
            'CERRADA'
        )

    def test_pago_exacto(self):

        response = self.pagar('64.00')

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data['vuelto'],
            '0.00'
        )

    def test_pago_parcial(self):

        response = self.pagar('30.00')

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data['saldo_pendiente'],
            '34.00'
        )

        self.atencion.refresh_from_db()

        self.assertEqual(
            self.atencion.estado,
            'POR_COBRAR'
        )

    def test_pago_electronico_superior(self):

        for metodo in ['YAPE', 'PLIN', 'TARJETA']:

            with self.subTest(metodo=metodo):

                response = self.pagar(
                    '100.00',
                    metodo
                )

                self.assertEqual(
                    response.status_code,
                    400
                )

        self.assertFalse(
            Pago.objects.filter(
                atencion=self.atencion
            ).exists()
        )

    def test_vuelto_despues_de_pago_parcial(self):

        self.pagar('30.00')

        response = self.pagar('50.00')

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data['vuelto'],
            '16.00'
        )

        self.assertEqual(
            response.data['pagado'],
            '64.00'
        )

        self.assertEqual(
            response.data['saldo_pendiente'],
            '0.00'
        )

    def test_vuelto_no_incrementa_ingresos(self):

        self.pagar('100.00')

        response = self.client.get(
            f'/api/turnos/{self.turno.id}/resumen/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            Decimal(str(response.data['total'])),
            Decimal('64.00')
        )

        self.assertEqual(
            Decimal(
                str(response.data['efectivo_esperado'])
            ),
            Decimal('164.00')
        )