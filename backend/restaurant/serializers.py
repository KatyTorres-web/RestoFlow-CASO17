from decimal import Decimal
from rest_framework import serializers
from .models import *


# ==========================================
# SERIALIZADOR DEL PERFIL DE USUARIO
# ==========================================

class PerfilSerializer(serializers.Serializer):
    username = serializers.CharField()
    rol = serializers.CharField()


# ==========================================
# SERIALIZADOR DE MESAS
# ==========================================

class MesaSerializer(serializers.ModelSerializer):
    estado = serializers.SerializerMethodField()
    atencion = serializers.SerializerMethodField()

    def obtener_atencion_activa(self, obj):
        if hasattr(obj, 'atenciones_activas'):
            return next(iter(obj.atenciones_activas), None)
        return obj.atenciones.filter(estado__in=Atencion.ESTADOS_ACTIVOS).first()

    def get_atencion(self, obj) -> int | None:
        atencion = self.obtener_atencion_activa(obj)
        return atencion.pk if atencion else None

    def get_estado(self, obj) -> str:
        atencion = self.obtener_atencion_activa(obj)
        return atencion.estado if atencion else 'LIBRE'

    class Meta:
        model = Mesa
        fields = '__all__'


# ==========================================
# SERIALIZADOR DE CATEGORÍAS
# ==========================================

class CategoriaSerializer(serializers.ModelSerializer):

    class Meta:
        model = Categoria
        fields = '__all__'


# ==========================================
# SERIALIZADOR DE PLATOS
# ==========================================

class PlatoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(
        source='categoria.nombre',
        read_only=True
    )

    precio = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('0.01')
    )

    class Meta:
        model = Plato
        fields = '__all__'


# ==========================================
# SERIALIZADOR DE DETALLES DE COMANDA
# ==========================================

class DetalleSerializer(serializers.ModelSerializer):
    mesa = serializers.IntegerField(
        source='comanda.atencion.mesa.numero',
        read_only=True
    )

    creada = serializers.DateTimeField(
        source='comanda.creada',
        read_only=True
    )

    class Meta:
        model = Detalle
        fields = '__all__'

        read_only_fields = [
            'comanda',
            'plato',
            'nombre',
            'cantidad',
            'precio',
            'observaciones',
            'actualizado'
        ]


# ==========================================
# SERIALIZADOR DE COMANDAS
# ==========================================

class ComandaSerializer(serializers.ModelSerializer):
    detalles = DetalleSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Comanda
        fields = '__all__'


# ==========================================
# SERIALIZADOR DE PAGOS
# ==========================================

class PagoSerializer(serializers.ModelSerializer):

    class Meta:
        model = Pago
        fields = '__all__'


# ==========================================
# SERIALIZADOR DE ATENCIONES
# ==========================================

class AtencionSerializer(serializers.ModelSerializer):
    comandas = ComandaSerializer(
        many=True,
        read_only=True
    )

    pagos = PagoSerializer(
        many=True,
        read_only=True
    )

    total = serializers.DecimalField(
        max_digits=14,
        decimal_places=2,
        read_only=True
    )

    pagado = serializers.DecimalField(
        max_digits=14,
        decimal_places=2,
        read_only=True
    )

    mesa_numero = serializers.IntegerField(
        source='mesa.numero',
        read_only=True
    )

    class Meta:
        model = Atencion
        fields = '__all__'


# ==========================================
# SERIALIZADOR DE TURNOS
# ==========================================

class TurnoSerializer(serializers.ModelSerializer):

    class Meta:
        model = Turno
        fields = '__all__'


# ==========================================
# VALIDACIÓN DE APERTURA DE MESA
# ==========================================

class AbrirMesa(serializers.Serializer):
    comensales = serializers.IntegerField(
        min_value=1,
        max_value=100
    )


# ==========================================
# VALIDACIÓN DE PLATOS DEL PEDIDO
# ==========================================

class Item(serializers.Serializer):
    plato = serializers.PrimaryKeyRelatedField(
        queryset=Plato.objects.filter(disponible=True)
    )

    cantidad = serializers.IntegerField(
        min_value=1,
        max_value=99
    )

    observaciones = serializers.CharField(
        max_length=250,
        required=False,
        allow_blank=True
    )


# ==========================================
# VALIDACIÓN DE PEDIDOS
# ==========================================

class Pedido(serializers.Serializer):
    items = Item(
        many=True,
        allow_empty=False
    )


# ==========================================
# VALIDACIÓN DE COBROS
# ==========================================

class Cobro(serializers.Serializer):

    monto = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal('0.01'),
        help_text=(
            'Importe recibido. Para efectivo puede '
            'superar el saldo pendiente.'
        )
    )

    metodo = serializers.ChoiceField(
        choices=[
            'EFECTIVO',
            'TARJETA',
            'YAPE',
            'PLIN'
        ]
    )
# RESPUESTA DEL PAGO Y CÁLCULO DEL VUELTO

class ResultadoCobroSerializer(AtencionSerializer):

    monto_recibido = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    monto_aplicado = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    vuelto = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    saldo_pendiente = serializers.DecimalField(
        max_digits=14,
        decimal_places=2,
        read_only=True
    )

    class Meta(AtencionSerializer.Meta):
        fields = '__all__'

# ==========================================
# VALIDACIÓN DE DIVISIÓN DE CUENTAS
# ==========================================

class Division(serializers.Serializer):
    personas = serializers.IntegerField(
        min_value=1,
        max_value=50
    )


# ==========================================
# VALIDACIÓN DE APERTURA DE CAJA
# ==========================================

class Apertura(serializers.Serializer):
    saldo_inicial = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal('0.00')
    )


# ==========================================
# VALIDACIÓN DE ESTADOS DEL KDS
# ==========================================

class Estado(serializers.Serializer):
    estado = serializers.ChoiceField(
        choices=[
            'PREPARACION',
            'LISTO'
        ]
    )