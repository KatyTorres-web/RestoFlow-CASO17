from rest_framework.pagination import PageNumberPagination
from rest_framework.utils.urls import replace_query_param


class PaginacionOpcional(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100
    page_query_description = 'Número de página. Sin este parámetro se devuelve una lista completa.'
    page_size_query_description = 'Resultados por página. Solo se aplica con page (10 por defecto, máximo 100).'

    def paginate_queryset(self, queryset, request, view=None):
        if self.page_query_param not in request.query_params:
            return None

        return super().paginate_queryset(queryset, request, view)

    def get_previous_link(self):
        if not self.page.has_previous():
            return None

        return replace_query_param(
            self.request.build_absolute_uri(),
            self.page_query_param,
            self.page.previous_page_number(),
        )

    def get_paginated_response_schema(self, schema):
        return {
            'description': 'Sin page se devuelve un arreglo. Con page se devuelve un objeto paginado.',
            'oneOf': [schema, super().get_paginated_response_schema(schema)],
        }
