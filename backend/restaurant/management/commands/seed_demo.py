import os
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User,Group
from restaurant.models import Mesa,Categoria,Plato
class Command(BaseCommand):
    help='Crea datos y usuarios locales de demostración sin borrar datos.'
    def handle(self,*args,**kwargs):
        password=os.getenv('DEMO_PASSWORD','RestoDemo2026!')
        for name,role in [('admin','Administrador'),('mesero','Mesero'),('cocina','Cocinero'),('caja','Cajero')]:
            group,_=Group.objects.get_or_create(name=role)
            user,created=User.objects.get_or_create(username=name)
            if created:
                user.set_password(password); user.is_staff=name=='admin'; user.is_superuser=name=='admin'; user.save(); user.groups.add(group)
        for i in range(1,9): Mesa.objects.get_or_create(numero=i,defaults={'capacidad':4})
        for cat,name,price,img in [('Principales','Lomo saltado','32.00','lomo'),('Principales','Ají de gallina','28.00','aji'),('Principales','Trucha frita','30.00','trucha'),('Principales','Arroz con pollo','24.00','arroz'),('Bebidas','Chicha morada','8.00','chicha'),('Bebidas','Limonada','7.00','limonada'),('Postres','Torta de chocolate','12.00','torta')]:
            c,_=Categoria.objects.get_or_create(nombre=cat); Plato.objects.get_or_create(nombre=name,defaults={'categoria':c,'precio':price,'imagen':img})
        self.stdout.write(self.style.SUCCESS('Datos de demostración preparados.'))
