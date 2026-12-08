from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('restaurant', '0003_cancelar_atencion_vacia'),
    ]

    operations = [
        migrations.AddField(
            model_name='pago',
            name='operacion_id',
            field=models.UUIDField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='pago',
            name='monto_recibido',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True),
        ),
        migrations.AddField(
            model_name='pago',
            name='resultado_operacion',
            field=models.JSONField(blank=True, null=True),
        ),
        migrations.AddConstraint(
            model_name='pago',
            constraint=models.UniqueConstraint(
                fields=('atencion', 'operacion_id'),
                name='pago_operacion_unica_por_atencion',
            ),
        ),
    ]
