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
