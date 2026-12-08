from decimal import Decimal
from django.db import transaction, IntegrityError, connection, models
from django.db.models import Sum, F, Prefetch
from django.utils import timezone
from django.http import JsonResponse
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, status
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema
from .filters import MesaFilter, PlatoFilter, AtencionFilter, CocinaFilter, TurnoFilter
from .pagination import PaginacionOpcional
from .serializers import *

def rol(user):
    if user.is_superuser: return 'Administrador'
    return user.groups.values_list('name',flat=True).first() or 'Sin rol'
def exigir(user,*roles):
    if rol(user) not in ('Administrador',*roles): raise PermissionDenied('No tiene permiso para esta operación.')
def validar(cls,request):
    s=cls(data=request.data); s.is_valid(raise_exception=True); return s.validated_data
def turno_activo():
    t=Turno.objects.select_for_update().filter(activo=True).first()
    if not t: raise ValidationError('Abra un turno de caja primero.')
    return t
@extend_schema(
    responses=PerfilSerializer,
    summary='Consultar perfil de usuario',
    description=(
        'Retorna el nombre de usuario y el rol '
        'del usuario autenticado en RestoFlow.'
    )
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def perfil(request):
    return Response({
        'username': request.user.username,
        'rol': rol(request.user)
    })


def health(request):
    try:
        with connection.cursor() as c: c.execute('SELECT 1')
        return JsonResponse({'status':'ok','database':'ok'})
    except Exception: return JsonResponse({'status':'unavailable'},status=503)
class CatalogoBase(viewsets.ModelViewSet):
    def filter_queryset(self, queryset):
        if self.action != 'list':
            return queryset

        return super().filter_queryset(queryset)

    def perform_create(self,s): exigir(self.request.user); s.save()
    def perform_update(self,s): exigir(self.request.user); s.save()
    def perform_destroy(self,obj):
        exigir(self.request.user)
        try: obj.delete()
        except IntegrityError: raise ValidationError('El registro tiene historial asociado.')
class MesaView(CatalogoBase):
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = MesaFilter
    ordering_fields = ['numero', 'capacidad']
    ordering = ['numero']

    def list(self,request,*args,**kwargs):
        exigir(request.user,'Mesero','Cajero'); return super().list(request,*args,**kwargs)
    def retrieve(self,request,*args,**kwargs):
        exigir(request.user,'Mesero','Cajero'); return super().retrieve(request,*args,**kwargs)
    queryset=Mesa.objects.all().order_by('numero'); serializer_class=MesaSerializer

    def get_queryset(self):
        return super().get_queryset().prefetch_related(
            Prefetch(
                'atenciones',
                queryset=Atencion.objects.filter(estado__in=Atencion.ESTADOS_ACTIVOS),
                to_attr='atenciones_activas',
            )
        )
    @extend_schema(request=AbrirMesa,responses=AtencionSerializer)
    @action(detail=True,methods=['post'])
    @transaction.atomic
    def abrir(self,request,pk=None):
        exigir(request.user,'Mesero'); data=validar(AbrirMesa,request); t=turno_activo()
        m=Mesa.objects.select_for_update().get(pk=self.get_object().pk)
        if not m.activa or m.atenciones.filter(estado__in=Atencion.ESTADOS_ACTIVOS).exists(): raise ValidationError('Mesa no disponible.')
        if data['comensales']>m.capacidad: raise ValidationError('Excede capacidad de la mesa.')
        a=Atencion.objects.create(mesa=m,turno=t,usuario=request.user,**data)
        return Response(AtencionSerializer(a).data,status=201)
class CategoriaView(CatalogoBase):
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['nombre']
    ordering_fields = ['id', 'nombre']
    ordering = ['nombre']

    queryset=Categoria.objects.all().order_by('nombre'); serializer_class=CategoriaSerializer
class PlatoView(CatalogoBase):
    pagination_class = PaginacionOpcional
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = PlatoFilter
    search_fields = ['nombre', 'descripcion', 'categoria__nombre']
    ordering_fields = ['nombre', 'precio', 'id']
    ordering = ['nombre']

    queryset=Plato.objects.select_related('categoria').all().order_by('nombre'); serializer_class=PlatoSerializer
class AtencionView(viewsets.ReadOnlyModelViewSet):
    pagination_class = PaginacionOpcional
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = AtencionFilter
    ordering_fields = ['id', 'apertura', 'mesa__numero']
    ordering = ['-apertura']

    def filter_queryset(self, queryset):
        if self.action != 'list':
            return queryset

        return super().filter_queryset(queryset)

    def initial(self,request,*args,**kwargs):
        super().initial(request,*args,**kwargs); exigir(request.user,'Mesero','Cajero')
    queryset=Atencion.objects.all().order_by('-apertura'); serializer_class=AtencionSerializer
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == 'list':
            queryset = queryset.exclude(estado='CANCELADA')
        if self.action in ('list', 'retrieve'):
            queryset = queryset.select_related('mesa', 'turno', 'usuario').prefetch_related(
                'comandas__detalles',
                'pagos',
            )
        return queryset

    def bloqueada(self):
        a=self.get_object(); Turno.objects.select_for_update().get(pk=a.turno_id); return Atencion.objects.select_for_update().get(pk=a.pk)
    @extend_schema(request=None, responses={204: None}, summary='Cancelar atención sin pedidos')
    @action(detail=True, methods=['post'])
    @transaction.atomic
    def cancelar(self, request, pk=None):
        exigir(request.user, 'Mesero')
        atencion = self.bloqueada()
        if atencion.estado == 'CANCELADA':
            return Response(status=status.HTTP_204_NO_CONTENT)
        if atencion.estado != 'OCUPADA' or atencion.comandas.exists() or atencion.pagos.exists():
            raise ValidationError('Solo se puede cancelar una mesa abierta sin comandas ni pagos.')
        atencion.estado = 'CANCELADA'
        atencion.save(update_fields=['estado'])
        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(request=Pedido,responses=AtencionSerializer)
    @action(detail=True,methods=['post'])
    @transaction.atomic
    def enviar(self,request,pk=None):
        exigir(request.user,'Mesero'); a=self.bloqueada(); data=validar(Pedido,request)
        if a.estado!='OCUPADA' or not a.turno.activo: raise ValidationError('La atención no admite pedidos.')
        c=Comanda.objects.create(atencion=a,usuario=request.user)
        for item in data['items']:
            p=item['plato']; Detalle.objects.create(comanda=c,plato=p,nombre=p.nombre,precio=p.precio,cantidad=item['cantidad'],observaciones=item.get('observaciones',''))
        return Response(AtencionSerializer(a).data,status=201)
    @extend_schema(request=None,responses=AtencionSerializer)
    @action(detail=True,methods=['post'])
    @transaction.atomic
    def precuenta(self,request,pk=None):
        exigir(request.user,'Mesero','Cajero'); a=self.bloqueada()
        if a.estado not in Atencion.ESTADOS_ACTIVOS or not a.total: raise ValidationError('No hay consumo activo.')
        if Detalle.objects.filter(comanda__atencion=a).exclude(estado='LISTO').exists(): raise ValidationError('Hay platos pendientes de cocina.')
        a.estado='POR_COBRAR'; a.save(update_fields=['estado']); return Response(AtencionSerializer(a).data)
    @extend_schema(request=Division,responses=dict)
    @action(detail=True,methods=['post'])
    def dividir(self,request,pk=None):
        exigir(request.user,'Cajero','Mesero'); a=self.get_object();
        if a.estado!='POR_COBRAR': raise ValidationError('Emita la precuenta primero.')
        n=validar(Division,request)['personas']; cents=int((a.total-a.pagado)*100); base,rest=divmod(cents,n)
        return Response({'importes':[str(Decimal(base+(i<rest))/100) for i in range(n)]})
    @extend_schema(
        request=Cobro,
        responses=ResultadoCobroSerializer,
        summary='Registrar pago y calcular vuelto',
        description=(
            'Registra pagos parciales o completos. '
            'Los pagos en efectivo pueden superar '
            'el saldo pendiente y generar vuelto.'
        )
    )
    @action(detail=True, methods=['post'])
    @transaction.atomic
    def pagar(self, request, pk=None):

        # Verificar permisos del usuario.
        exigir(request.user, 'Cajero')

        # Bloquear la atención durante el pago.
        a = self.bloqueada()

        # Validar los datos recibidos.
        data = validar(Cobro, request)

        # Verificar el estado de la atención.
        if (
            a.estado != 'POR_COBRAR'
            or not a.turno.activo
        ):
            raise ValidationError(
                'Emita la precuenta primero.'
            )

        # Calcular el saldo pendiente.
        saldo = a.total - a.pagado

        if saldo <= Decimal('0.00'):
            raise ValidationError(
                'La atención no tiene saldo pendiente.'
            )

        monto_recibido = data['monto']
        metodo = data['metodo']

        # Los pagos electrónicos no generan vuelto.
        if (
            metodo != 'EFECTIVO'
            and monto_recibido > saldo
        ):
            raise ValidationError(
                'El importe supera el saldo pendiente. '
                'Solo los pagos en efectivo permiten vuelto.'
            )

        # Determinar el importe real del pago.
        monto_aplicado = min(
            monto_recibido,
            saldo
        )

        # Calcular el vuelto.
        vuelto = monto_recibido - monto_aplicado

        # Calcular el saldo después del pago.
        saldo_restante = saldo - monto_aplicado

        # Registrar únicamente el importe aplicado.
        Pago.objects.create(
            atencion=a,
            usuario=request.user,
            monto=monto_aplicado,
            metodo=metodo
        )

        # Cerrar la atención si se pagó completamente.
        if saldo_restante == Decimal('0.00'):

            a.estado = 'CERRADA'

            a.save(
                update_fields=['estado']
            )

        # Agregar información complementaria
        # a la respuesta de la atención.
        a.monto_recibido = monto_recibido
        a.monto_aplicado = monto_aplicado
        a.vuelto = vuelto
        a.saldo_pendiente = saldo_restante

        return Response(
            ResultadoCobroSerializer(a).data,
            status=status.HTTP_200_OK
        )
class CocinaView(viewsets.ReadOnlyModelViewSet):
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = CocinaFilter
    search_fields = ['nombre', 'observaciones']
    ordering_fields = ['id', 'comanda__creada', 'actualizado']
    ordering = ['comanda__creada', 'id']

    def filter_queryset(self, queryset):
        if self.action != 'list':
            return queryset

        return super().filter_queryset(queryset)

    def initial(self,request,*args,**kwargs):
        super().initial(request,*args,**kwargs); exigir(request.user,'Mesero','Cocinero')
    serializer_class=DetalleSerializer
    def get_queryset(self): return Detalle.objects.filter(comanda__atencion__turno__activo=True,comanda__atencion__estado__in=['OCUPADA','POR_COBRAR']).select_related('comanda__atencion__mesa','plato').order_by('comanda__creada','id')
    @extend_schema(request=Estado,responses=DetalleSerializer)
    @action(detail=True,methods=['patch'])
    @transaction.atomic
    def estado(self,request,pk=None):
        exigir(request.user,'Cocinero'); original=self.get_object(); Turno.objects.select_for_update().get(pk=original.comanda.atencion.turno_id); d=Detalle.objects.select_for_update().get(pk=original.pk); nuevo=validar(Estado,request)['estado']
        if {'PENDIENTE':'PREPARACION','PREPARACION':'LISTO'}.get(d.estado)!=nuevo: raise ValidationError('Transición de estado inválida.')
        d.estado=nuevo; d.save(); return Response(DetalleSerializer(d).data)
class TurnoView(viewsets.ReadOnlyModelViewSet):
    pagination_class = PaginacionOpcional
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = TurnoFilter
    ordering_fields = ['id', 'apertura', 'cierre']
    ordering = ['-apertura']

    def filter_queryset(self, queryset):
        if self.action != 'list':
            return queryset

        return super().filter_queryset(queryset)

    def initial(self,request,*args,**kwargs):
        super().initial(request,*args,**kwargs); exigir(request.user,'Mesero','Cajero')
    queryset=Turno.objects.all().order_by('-apertura'); serializer_class=TurnoSerializer
    @extend_schema(request=Apertura,responses=TurnoSerializer)
    @action(detail=False,methods=['post'])
    def abrir(self,request):
        exigir(request.user,'Cajero'); data=validar(Apertura,request)
        try:
            with transaction.atomic(): t=Turno.objects.create(usuario=request.user,**data)
        except IntegrityError: raise ValidationError('Ya hay un turno abierto.')
        return Response(TurnoSerializer(t).data,status=201)
    @extend_schema(request=None,responses=dict)
    @action(detail=True,methods=['post'])
    @transaction.atomic
    def cerrar(self,request,pk=None):
        exigir(request.user,'Cajero'); t=Turno.objects.select_for_update().get(pk=self.get_object().pk)
        if not t.activo: raise ValidationError('Turno ya cerrado.')
        if t.atenciones.filter(estado__in=Atencion.ESTADOS_ACTIVOS).exists(): raise ValidationError('Hay mesas sin cobrar.')
        t.activo=False; t.cierre=timezone.now(); t.save(); return Response(resumen(t))
    @extend_schema(responses=dict)
    @action(detail=True,methods=['get'])
    def resumen(self,request,pk=None): exigir(request.user,'Cajero'); return Response(resumen(self.get_object()))
def resumen(t):
    pagos=Pago.objects.filter(atencion__turno=t); metodos=list(pagos.values('metodo').annotate(total=Sum('monto')).order_by('metodo'))
    total=pagos.aggregate(total=Sum('monto'))['total'] or Decimal('0.00'); efectivo=pagos.filter(metodo='EFECTIVO').aggregate(total=Sum('monto'))['total'] or Decimal('0.00')
    ranking=list(Detalle.objects.filter(comanda__atencion__turno=t,comanda__atencion__estado='CERRADA').values('plato_id','nombre').annotate(cantidad_vendida=Sum('cantidad'),ingresos=Sum(F('cantidad')*F('precio'),output_field=models.DecimalField(max_digits=14,decimal_places=2))).order_by('-cantidad_vendida','nombre'))
    return {'turno':TurnoSerializer(t).data,'total':total,'efectivo_esperado':t.saldo_inicial+efectivo,'metodos':metodos,'ranking':ranking,'mesas_atendidas':t.atenciones.filter(estado='CERRADA').count()}
