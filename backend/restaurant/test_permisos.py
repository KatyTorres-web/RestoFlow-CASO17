from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import transaction
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Atencion, Categoria, Comanda, Detalle, Mesa, Plato, Turno


class PermisosAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        usuarios = get_user_model()
        admin = usuarios.objects.create(username='admin_permisos', is_superuser=True)
        cls.usuarios = {'Administrador': admin}
        for rol in ('Mesero', 'Cocinero', 'Cajero'):
            usuario = usuarios.objects.create(username=f'permisos_{rol.lower()}')
            usuario.groups.add(Group.objects.create(name=rol))
            cls.usuarios[rol] = usuario

        cls.turno = Turno.objects.create(usuario=admin)
        cls.mesa = Mesa.objects.create(numero=1, capacidad=4)
        cls.vacia = Atencion.objects.create(
            mesa=Mesa.objects.create(numero=2), turno=cls.turno, usuario=admin,
        )
        cls.ocupada = Atencion.objects.create(
            mesa=Mesa.objects.create(numero=3), turno=cls.turno, usuario=admin,
        )
        cls.por_cobrar = Atencion.objects.create(
            mesa=Mesa.objects.create(numero=4), turno=cls.turno, usuario=admin,
            estado='POR_COBRAR',
        )
        categoria = Categoria.objects.create(nombre='Principales')
        cls.categoria_editable = Categoria.objects.create(nombre='Editable')
        cls.plato = Plato.objects.create(
            categoria=categoria, nombre='Lomo saltado', precio=Decimal('32.00'),
        )
        for atencion in (cls.ocupada, cls.por_cobrar):
            comanda = Comanda.objects.create(atencion=atencion, usuario=admin)
            Detalle.objects.create(
                comanda=comanda, plato=cls.plato, nombre=cls.plato.nombre,
                cantidad=1, precio=cls.plato.precio, estado='LISTO',
            )

        atencion_kds = Atencion.objects.create(
            mesa=Mesa.objects.create(numero=5), turno=cls.turno, usuario=admin,
        )
        comanda_kds = Comanda.objects.create(atencion=atencion_kds, usuario=admin)
        cls.detalle = Detalle.objects.create(
            comanda=comanda_kds, plato=cls.plato, nombre=cls.plato.nombre,
            cantidad=1, precio=cls.plato.precio,
        )

    def setUp(self):
        self.client = APIClient()

    def autenticar(self, rol):
        self.client.force_authenticate(user=self.usuarios[rol])

    def comprobar_roles(self, metodo, ruta, permitido, *roles, datos=None):
        autorizados = {'Administrador', *roles}
        for rol in self.usuarios:
            with self.subTest(rol=rol), transaction.atomic():
                self.autenticar(rol)
                respuesta = getattr(self.client, metodo)(ruta, datos, format='json')
                esperado = permitido if rol in autorizados else 403
                self.assertEqual(respuesta.status_code, esperado, getattr(respuesta, 'data', None))
                transaction.set_rollback(True)

    def test_consultar_mesas(self):
        self.comprobar_roles('get', '/api/mesas/', 200, 'Mesero', 'Cajero')

    def test_abrir_mesa(self):
        self.comprobar_roles(
            'post', f'/api/mesas/{self.mesa.pk}/abrir/', 201,
            'Mesero', datos={'comensales': 2},
        )

    def test_cancelar_mesa_vacia(self):
        self.comprobar_roles('post', f'/api/atenciones/{self.vacia.pk}/cancelar/', 204, 'Mesero')

    def test_enviar_comanda(self):
        self.comprobar_roles(
            'post', f'/api/atenciones/{self.ocupada.pk}/enviar/', 201,
            'Mesero', datos={'items': [{'plato': self.plato.pk, 'cantidad': 1}]},
        )

    def test_consultar_kds(self):
        self.comprobar_roles('get', '/api/cocina/', 200, 'Mesero', 'Cocinero')

    def test_cambiar_estado_kds(self):
        self.comprobar_roles(
            'patch', f'/api/cocina/{self.detalle.pk}/estado/', 200,
            'Cocinero', datos={'estado': 'PREPARACION'},
        )

    def test_emitir_precuenta(self):
        self.comprobar_roles(
            'post', f'/api/atenciones/{self.ocupada.pk}/precuenta/', 200, 'Mesero', 'Cajero',
        )

    def test_dividir_cuenta(self):
        self.comprobar_roles(
            'post', f'/api/atenciones/{self.por_cobrar.pk}/dividir/', 200,
            'Mesero', 'Cajero', datos={'personas': 2},
        )

    def test_registrar_pago(self):
        self.comprobar_roles(
            'post', f'/api/atenciones/{self.por_cobrar.pk}/pagar/', 200,
            'Cajero', datos={'monto': '30.00', 'metodo': 'EFECTIVO'},
        )

    def test_abrir_turno(self):
        self.turno.activo = False
        self.turno.save(update_fields=['activo'])
        self.comprobar_roles(
            'post', '/api/turnos/abrir/', 201, 'Cajero', datos={'saldo_inicial': '100.00'},
        )

    def test_cerrar_turno(self):
        self.turno.activo = False
        self.turno.save(update_fields=['activo'])
        turno = Turno.objects.create(usuario=self.usuarios['Administrador'])
        self.comprobar_roles('post', f'/api/turnos/{turno.pk}/cerrar/', 200, 'Cajero')

    def test_consultar_reporte_de_caja(self):
        self.comprobar_roles('get', f'/api/turnos/{self.turno.pk}/resumen/', 200, 'Cajero')

    def test_administrar_catalogos(self):
        self.comprobar_roles('post', '/api/categorias/', 201, datos={'nombre': 'Nueva'})
        ruta = f'/api/categorias/{self.categoria_editable.pk}/'
        self.comprobar_roles('patch', ruta, 200, datos={'nombre': 'Actualizada'})
        self.comprobar_roles('delete', ruta, 204)

        self.comprobar_roles('post', '/api/mesas/', 201, datos={'numero': 6, 'capacidad': 4})
        ruta = f'/api/mesas/{self.mesa.pk}/'
        self.comprobar_roles('patch', ruta, 200, datos={'capacidad': 5})
        self.comprobar_roles('delete', ruta, 204)

        datos = {'nombre': 'Sopa', 'categoria': self.categoria_editable.pk, 'precio': '12.00'}
        self.comprobar_roles('post', '/api/platos/', 201, datos=datos)
        plato = Plato.objects.create(nombre='Sopa', categoria=self.categoria_editable, precio='12.00')
        ruta = f'/api/platos/{plato.pk}/'
        self.comprobar_roles('patch', ruta, 200, datos={'precio': '15.00'})
        self.comprobar_roles('delete', ruta, 204)

    def test_usuario_anonimo_sin_acceso(self):
        self.client.force_authenticate(user=None)
        respuesta = self.client.get('/api/mesas/')
        self.assertEqual(respuesta.status_code, 401)
