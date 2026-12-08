from django.db import models
from django.conf import settings
from django.db.models import Q
from decimal import Decimal
class Mesa(models.Model):
    numero=models.PositiveIntegerField(unique=True)
    capacidad=models.PositiveIntegerField(default=4)
    activa=models.BooleanField(default=True)
    def __str__(self): return f'Mesa {self.numero}'
class Categoria(models.Model):
    nombre=models.CharField(max_length=80,unique=True)
    def __str__(self): return self.nombre
class Plato(models.Model):
    categoria=models.ForeignKey(Categoria,on_delete=models.PROTECT)
    nombre=models.CharField(max_length=120,unique=True)
    descripcion=models.TextField(blank=True)
    precio=models.DecimalField(max_digits=10,decimal_places=2)
    disponible=models.BooleanField(default=True)
    imagen=models.CharField(max_length=100,blank=True)
    def __str__(self): return self.nombre
class Turno(models.Model):
    apertura=models.DateTimeField(auto_now_add=True)
    cierre=models.DateTimeField(null=True,blank=True)
    saldo_inicial=models.DecimalField(max_digits=12,decimal_places=2,default=0)
    usuario=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    activo=models.BooleanField(default=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['activo'],condition=Q(activo=True),name='un_turno_activo')]
class Atencion(models.Model):
    ESTADOS_ACTIVOS = ('OCUPADA', 'POR_COBRAR')
    mesa=models.ForeignKey(Mesa,on_delete=models.PROTECT,related_name='atenciones')
    turno=models.ForeignKey(Turno,on_delete=models.PROTECT,related_name='atenciones')
    usuario=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    comensales=models.PositiveIntegerField(default=1)
    apertura=models.DateTimeField(auto_now_add=True)
    estado=models.CharField(max_length=12,choices=[('OCUPADA','Ocupada'),('POR_COBRAR','Por cobrar'),('CERRADA','Cerrada'),('CANCELADA','Cancelada')],default='OCUPADA')
    class Meta:
        constraints=[models.UniqueConstraint(fields=['mesa'],condition=Q(estado__in=('OCUPADA', 'POR_COBRAR')),name='una_atencion_activa')]
    @property
    def total(self):
        return sum(
            (
                detalle.precio * detalle.cantidad
                for comanda in self.comandas.all()
                for detalle in comanda.detalles.all()
            ),
            Decimal('0.00'),
        )

    @property
    def pagado(self):
        return sum((pago.monto for pago in self.pagos.all()), Decimal('0.00'))

class Comanda(models.Model):
    atencion=models.ForeignKey(Atencion,on_delete=models.PROTECT,related_name='comandas')
    creada=models.DateTimeField(auto_now_add=True)
    usuario=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
class Detalle(models.Model):
    comanda=models.ForeignKey(Comanda,on_delete=models.PROTECT,related_name='detalles')
    plato=models.ForeignKey(Plato,on_delete=models.PROTECT)
    nombre=models.CharField(max_length=120)
    cantidad=models.PositiveIntegerField()
    precio=models.DecimalField(max_digits=10,decimal_places=2)
    observaciones=models.CharField(max_length=250,blank=True)
    estado=models.CharField(max_length=15,choices=[('PENDIENTE','Pendiente'),('PREPARACION','En preparación'),('LISTO','Listo')],default='PENDIENTE')
    actualizado=models.DateTimeField(auto_now=True)
class Pago(models.Model):
    atencion = models.ForeignKey(Atencion, on_delete=models.PROTECT, related_name='pagos')
    monto = models.DecimalField(max_digits=12, decimal_places=2)
    metodo = models.CharField(
        max_length=12,
        choices=[(x, x.title()) for x in ['EFECTIVO', 'TARJETA', 'YAPE', 'PLIN']],
    )
    fecha = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    operacion_id = models.UUIDField(null=True, blank=True)
    monto_recibido = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    resultado_operacion = models.JSONField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['atencion', 'operacion_id'],
                name='pago_operacion_unica_por_atencion',
            ),
        ]


class IntentoAutenticacion(models.Model):
    identificador = models.CharField(
        max_length=64,
        unique=True
    )

    intentos_fallidos = models.PositiveIntegerField(
        default=0
    )

    bloqueado_hasta = models.DateTimeField(
        null=True,
        blank=True
    )

    actualizado = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = 'Intento de autenticación'
        verbose_name_plural = 'Intentos de autenticación'

    def __str__(self):
        return self.identificador