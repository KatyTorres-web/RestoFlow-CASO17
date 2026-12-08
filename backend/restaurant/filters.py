from django_filters import rest_framework as filters

from .models import (
    Mesa,
    Plato,
    Atencion,
    Detalle,
    Turno,
)


class MesaFilter(filters.FilterSet):

    estado = filters.ChoiceFilter(
        choices=[
            ('LIBRE', 'Libre'),
            ('OCUPADA', 'Ocupada'),
            ('POR_COBRAR', 'Por cobrar'),
        ],
        method='filtrar_estado'
    )

    def filtrar_estado(self, queryset, name, value):

        if value == 'LIBRE':
            return queryset.exclude(
                atenciones__estado__in=Atencion.ESTADOS_ACTIVOS
            )

        return queryset.filter(
            atenciones__estado=value
        ).distinct()

    class Meta:
        model = Mesa

        fields = [
            'numero',
            'capacidad',
            'activa',
        ]


class PlatoFilter(filters.FilterSet):

    precio_min = filters.NumberFilter(
        field_name='precio',
        lookup_expr='gte'
    )

    precio_max = filters.NumberFilter(
        field_name='precio',
        lookup_expr='lte'
    )

    class Meta:
        model = Plato

        fields = [
            'categoria',
            'disponible',
        ]


class AtencionFilter(filters.FilterSet):

    fecha_desde = filters.DateFilter(
        field_name='apertura',
        lookup_expr='date__gte'
    )

    fecha_hasta = filters.DateFilter(
        field_name='apertura',
        lookup_expr='date__lte'
    )

    class Meta:
        model = Atencion

        fields = [
            'mesa',
            'turno',
            'estado',
        ]


class CocinaFilter(filters.FilterSet):

    mesa = filters.NumberFilter(
        field_name='comanda__atencion__mesa_id'
    )

    class Meta:
        model = Detalle

        fields = [
            'estado',
            'plato',
        ]


class TurnoFilter(filters.FilterSet):

    fecha = filters.DateFilter(
        field_name='apertura',
        lookup_expr='date'
    )

    class Meta:
        model = Turno

        fields = [
            'activo',
        ]