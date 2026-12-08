from django.conf import settings
from django.db import migrations, models
from django.db.models import Q

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name='Mesa',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('numero', models.PositiveIntegerField(unique=True)),
                ('capacidad', models.PositiveIntegerField(default=4)),
                ('activa', models.BooleanField(default=True)),
            ],
        ),
        migrations.CreateModel(
            name='Categoria',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=80, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='Plato',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('categoria', models.ForeignKey('restaurant.categoria', on_delete=models.PROTECT)),
                ('nombre', models.CharField(max_length=120, unique=True)),
                ('descripcion', models.TextField(blank=True)),
                ('precio', models.DecimalField(max_digits=10, decimal_places=2)),
                ('disponible', models.BooleanField(default=True)),
                ('imagen', models.CharField(max_length=100, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='Turno',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('apertura', models.DateTimeField(auto_now_add=True)),
                ('cierre', models.DateTimeField(null=True, blank=True)),
                ('saldo_inicial', models.DecimalField(max_digits=12, decimal_places=2, default=0)),
                ('usuario', models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)),
                ('activo', models.BooleanField(default=True)),
            ],
            options={'constraints': [models.UniqueConstraint(fields=['activo'], condition=Q(activo=True), name='un_turno_activo')]},
        ),
        migrations.CreateModel(
            name='Atencion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('mesa', models.ForeignKey('restaurant.mesa', on_delete=models.PROTECT, related_name='atenciones')),
                ('turno', models.ForeignKey('restaurant.turno', on_delete=models.PROTECT, related_name='atenciones')),
                ('usuario', models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)),
                ('comensales', models.PositiveIntegerField(default=1)),
                ('apertura', models.DateTimeField(auto_now_add=True)),
                ('estado', models.CharField(max_length=12, choices=[('OCUPADA', 'Ocupada'), ('POR_COBRAR', 'Por cobrar'), ('CERRADA', 'Cerrada')], default='OCUPADA')),
            ],
            options={'constraints': [models.UniqueConstraint(fields=['mesa'], condition=~Q(estado='CERRADA'), name='una_atencion_activa')]},
        ),
        migrations.CreateModel(
            name='Comanda',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('atencion', models.ForeignKey('restaurant.atencion', on_delete=models.PROTECT, related_name='comandas')),
                ('creada', models.DateTimeField(auto_now_add=True)),
                ('usuario', models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)),
            ],
        ),
        migrations.CreateModel(
            name='Detalle',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('comanda', models.ForeignKey('restaurant.comanda', on_delete=models.PROTECT, related_name='detalles')),
                ('plato', models.ForeignKey('restaurant.plato', on_delete=models.PROTECT)),
                ('nombre', models.CharField(max_length=120)),
                ('cantidad', models.PositiveIntegerField()),
                ('precio', models.DecimalField(max_digits=10, decimal_places=2)),
                ('observaciones', models.CharField(max_length=250, blank=True)),
                ('estado', models.CharField(max_length=15, choices=[('PENDIENTE', 'Pendiente'), ('PREPARACION', 'En preparación'), ('LISTO', 'Listo')], default='PENDIENTE')),
                ('actualizado', models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.CreateModel(
            name='Pago',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('atencion', models.ForeignKey('restaurant.atencion', on_delete=models.PROTECT, related_name='pagos')),
                ('monto', models.DecimalField(max_digits=12, decimal_places=2)),
                ('metodo', models.CharField(max_length=12, choices=[(x, x.title()) for x in ['EFECTIVO', 'TARJETA', 'YAPE', 'PLIN']])),
                ('fecha', models.DateTimeField(auto_now_add=True)),
                ('usuario', models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)),
            ],
        ),
    ]
