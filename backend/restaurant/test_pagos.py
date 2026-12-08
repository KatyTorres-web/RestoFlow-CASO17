from decimal import Decimal
from uuid import uuid4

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

    def pagar(self, monto, metodo='EFECTIVO', operacion_id=None):
        datos = {'monto': monto, 'metodo': metodo}
        if operacion_id is not None:
            datos['operacion_id'] = str(operacion_id)
        return self.client.post(self.url, datos, format='json')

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

    def test_reintento_devuelve_resultado_original_incluso_despues_de_cerrar(self):
        operacion = uuid4()
        original = self.pagar('30.00', operacion_id=operacion)
        self.assertEqual(original.status_code, 200)
        self.assertEqual(self.pagar('30.00', operacion_id=operacion).json(), original.json())

        cierre = self.pagar('50.00', operacion_id=uuid4())
        self.assertEqual(cierre.status_code, 200)
        self.assertEqual(cierre.data['estado'], 'CERRADA')
        self.assertEqual(cierre.data['vuelto'], '16.00')
        self.assertEqual(self.pagar('30.00', operacion_id=operacion).json(), original.json())
        self.assertEqual(Pago.objects.filter(atencion=self.atencion).count(), 2)

    def test_reintento_del_pago_que_cerro_la_atencion_conserva_vuelto(self):
        operacion = uuid4()
        original = self.pagar('100.00', operacion_id=operacion)
        self.assertEqual(original.status_code, 200)
        self.assertEqual(original.data['vuelto'], '36.00')

        repetido = self.pagar('100.00', operacion_id=operacion)
        self.assertEqual(repetido.status_code, 200)
        self.assertEqual(repetido.json(), original.json())

        pago = Pago.objects.get(atencion=self.atencion)
        self.assertEqual(pago.monto, Decimal('64.00'))
        self.assertEqual(pago.monto_recibido, Decimal('100.00'))
        detalle = self.client.get(f'/api/atenciones/{self.atencion.id}/')
        self.assertEqual(detalle.status_code, 200)
        self.assertNotIn('resultado_operacion', detalle.data['pagos'][0])

    def test_uuid_reutilizado_con_datos_distintos_devuelve_conflicto(self):
        operacion = uuid4()
        self.assertEqual(self.pagar('30.00', operacion_id=operacion).status_code, 200)
        self.assertEqual(self.pagar('31.00', operacion_id=operacion).status_code, 409)
        self.assertEqual(self.pagar('30.00', 'YAPE', operacion).status_code, 409)
        self.assertEqual(Pago.objects.filter(atencion=self.atencion).count(), 1)

    def test_dos_pagos_del_mismo_importe_con_uuid_distintos(self):
        for _ in range(2):
            respuesta = self.pagar('30.00', operacion_id=uuid4())
            self.assertEqual(respuesta.status_code, 200)

        self.assertEqual(respuesta.data['saldo_pendiente'], '4.00')
        self.assertEqual(Pago.objects.filter(atencion=self.atencion).count(), 2)

    def test_pago_duplicado_no_genera_otro_registro(self):
        datos = {
            'monto': '30.00',
            'metodo': 'EFECTIVO',
            'operacion_id': str(uuid4()),
        }
        primera = self.client.post(self.url, datos, format='json')
        segunda = self.client.post(self.url, datos, format='json')

        self.assertEqual(primera.status_code, 200)
        self.assertEqual(segunda.status_code, 200)
        self.assertEqual(Pago.objects.filter(atencion=self.atencion).count(), 1)
        self.assertEqual(self.atencion.pagado, Decimal('30.00'))
