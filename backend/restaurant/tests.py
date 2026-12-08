from django.test import TestCase
from django.core.management import call_command
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from .models import Mesa,Plato,Detalle,Atencion
class FlujoCaso17(TestCase):
    def setUp(self):
        call_command('seed_demo'); self.client=APIClient()
        self.client.force_authenticate(User.objects.get(username='admin'))
    def test_flujo_completo(self):
        c=self.client
        t=c.post('/api/turnos/abrir/',{'saldo_inicial':'100.00'},format='json'); self.assertEqual(t.status_code,201,t.data); tid=t.data['id']
        m=Mesa.objects.first(); p=Plato.objects.get(nombre='Lomo saltado')
        a=c.post(f'/api/mesas/{m.id}/abrir/',{'comensales':2},format='json'); self.assertEqual(a.status_code,201,a.data); aid=a.data['id']
        self.assertEqual(c.post(f'/api/mesas/{m.id}/abrir/',{'comensales':2},format='json').status_code,400)
        self.assertEqual(c.get(f'/api/mesas/{m.id}/').data['estado'],'OCUPADA')
        self.assertEqual(c.post(f'/api/atenciones/{aid}/enviar/',{'items':[{'plato':p.id,'cantidad':2}]},format='json').status_code,201)
        d=Detalle.objects.get(); self.assertEqual(c.get('/api/cocina/').data[0]['estado'],'PENDIENTE')
        self.assertEqual(c.post(f'/api/atenciones/{aid}/precuenta/').status_code,400)
        for state in ['PREPARACION','LISTO']:
            self.assertEqual(c.patch(f'/api/cocina/{d.id}/estado/',{'estado':state},format='json').status_code,200)
        self.assertEqual(c.post(f'/api/atenciones/{aid}/precuenta/').data['total'],'64.00')
        self.assertEqual(c.get(f'/api/mesas/{m.id}/').data['estado'],'POR_COBRAR')
        division=c.post(f'/api/atenciones/{aid}/dividir/',{'personas':3},format='json'); from decimal import Decimal
        self.assertEqual(sum(map(Decimal,division.data['importes'])),Decimal('64.00'))
        for amount in ['30.00','34.00']:
            self.assertEqual(c.post(f'/api/atenciones/{aid}/pagar/',{'monto':amount,'metodo':'EFECTIVO'},format='json').status_code,200)
        self.assertEqual(c.get(f'/api/mesas/{m.id}/').data['estado'],'LIBRE')
        self.assertEqual(c.post(f'/api/atenciones/{aid}/pagar/',{'monto':'1.00','metodo':'EFECTIVO'},format='json').status_code,400)
        cierre=c.post(f'/api/turnos/{tid}/cerrar/'); self.assertEqual(cierre.status_code,200,cierre.data); self.assertEqual(cierre.data['ranking'][0]['cantidad_vendida'],2)
    def test_roles(self):
        self.client.force_authenticate(User.objects.get(username='mesero'))
        self.assertEqual(self.client.post('/api/turnos/abrir/',{'saldo_inicial':'0'},format='json').status_code,403)
        self.client.force_authenticate(None); self.assertEqual(self.client.get('/api/mesas/').status_code,401)

    def test_cancelar_atencion_vacia_libera_mesa_y_permite_cerrar_turno(self):
        self.client.force_authenticate(User.objects.get(username='admin'))
        turno = self.client.post('/api/turnos/abrir/', {'saldo_inicial': '0.00'}, format='json').data
        self.client.force_authenticate(User.objects.get(username='mesero'))
        mesa = Mesa.objects.first()
        apertura = f'/api/mesas/{mesa.pk}/abrir/'
        atencion = self.client.post(apertura, {'comensales': 2}, format='json').data
        url = f"/api/atenciones/{atencion['id']}/cancelar/"

        self.assertEqual(self.client.post(url).status_code, 204)
        self.assertEqual(self.client.get(f'/api/mesas/{mesa.pk}/').data['estado'], 'LIBRE')
        self.assertEqual(Atencion.objects.get(pk=atencion['id']).estado, 'CANCELADA')
        self.assertEqual(self.client.get('/api/atenciones/').data, [])
        self.assertEqual(self.client.post(url).status_code, 204)

        nueva = self.client.post(apertura, {'comensales': 2}, format='json')
        self.assertEqual(nueva.status_code, 201)
        self.assertNotEqual(nueva.data['id'], atencion['id'])
        self.assertEqual(self.client.post(f"/api/atenciones/{nueva.data['id']}/cancelar/").status_code, 204)

        self.client.force_authenticate(User.objects.get(username='admin'))
        cierre = self.client.post(f"/api/turnos/{turno['id']}/cerrar/")
        self.assertEqual(cierre.status_code, 200)
        self.assertEqual(cierre.data['mesas_atendidas'], 0)

    def test_cancelar_rechaza_cajero_y_protege_comandas_enviadas(self):
        self.client.post('/api/turnos/abrir/', {'saldo_inicial': '0.00'}, format='json')
        mesa = Mesa.objects.first()
        plato = Plato.objects.get(nombre='Lomo saltado')
        atencion = self.client.post(f'/api/mesas/{mesa.pk}/abrir/', {'comensales': 2}, format='json').data
        ruta = f"/api/atenciones/{atencion['id']}/"

        self.client.force_authenticate(User.objects.get(username='caja'))
        self.assertEqual(self.client.post(ruta + 'cancelar/').status_code, 403)

        self.client.force_authenticate(User.objects.get(username='mesero'))
        pedido = self.client.post(ruta + 'enviar/', {'items': [{'plato': plato.pk, 'cantidad': 1}]}, format='json')
        self.assertEqual(pedido.status_code, 201)
        self.assertEqual(self.client.post(ruta + 'cancelar/').status_code, 400)
        self.assertEqual(self.client.get(f'/api/mesas/{mesa.pk}/').data['estado'], 'OCUPADA')
        self.assertEqual(len(self.client.get(ruta).data['comandas']), 1)
