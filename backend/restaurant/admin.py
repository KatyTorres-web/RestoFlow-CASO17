from django.contrib import admin
from .models import Mesa,Categoria,Plato,Turno,Atencion,Comanda,Detalle,Pago
@admin.register(Plato)
class PlatoAdmin(admin.ModelAdmin):
    list_display=('nombre','categoria','precio','disponible'); list_filter=('categoria','disponible'); search_fields=('nombre',)
@admin.register(Mesa)
class MesaAdmin(admin.ModelAdmin):
    list_display=('numero','capacidad','activa'); list_filter=('activa',)
admin.site.register(Categoria)
for model in (Turno,Atencion,Comanda,Detalle,Pago):
    class HistorialAdmin(admin.ModelAdmin):
        def has_add_permission(self,request): return False
        def has_change_permission(self,request,obj=None): return False
        def has_delete_permission(self,request,obj=None): return False
    admin.site.register(model,HistorialAdmin)
