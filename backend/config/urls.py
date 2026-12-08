from django.contrib import admin
from django.urls import path,include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView,TokenRefreshView
from drf_spectacular.views import SpectacularAPIView,SpectacularSwaggerView
from restaurant.views import *
r=DefaultRouter()
for name,view in [('mesas',MesaView),('categorias',CategoriaView),('platos',PlatoView),('atenciones',AtencionView),('cocina',CocinaView),('turnos',TurnoView)]: r.register(name,view,basename=name)
urlpatterns=[path('admin/',admin.site.urls),path('api/',include(r.urls)),path('api/auth/login/',TokenObtainPairView.as_view()),path('api/auth/refresh/',TokenRefreshView.as_view()),path('api/auth/perfil/',perfil),path('api/schema/',SpectacularAPIView.as_view(),name='schema'),path('api/docs/',SpectacularSwaggerView.as_view(url_name='schema')),path('health/',health)]
