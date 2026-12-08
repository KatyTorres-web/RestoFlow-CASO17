import hashlib
import math

from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from rest_framework.exceptions import (
    AuthenticationFailed,
    Throttled,
)

from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
)

from .models import IntentoAutenticacion


class LoginSeguroSerializer(TokenObtainPairSerializer):

    def validate(self, attrs):

        max_intentos = settings.LOGIN_MAX_ATTEMPTS
        segundos_bloqueo = settings.LOGIN_LOCKOUT_SECONDS

        username = str(
            attrs.get(self.username_field, '')
        ).strip().casefold()

        identificador = hashlib.sha256(
            username.encode('utf-8')
        ).hexdigest()

        error = None
        resultado = None
        espera = None

        with transaction.atomic():

            intento, _ = (
                IntentoAutenticacion.objects
                .select_for_update()
                .get_or_create(
                    identificador=identificador
                )
            )

            ahora = timezone.now()

            # Comprobar si existe un bloqueo activo.
            if (
                intento.bloqueado_hasta
                and intento.bloqueado_hasta > ahora
            ):

                espera = math.ceil(
                    (
                        intento.bloqueado_hasta - ahora
                    ).total_seconds()
                )

            else:

                # Reiniciar después del bloqueo
                # o de un periodo sin intentos.
                if (
                    intento.bloqueado_hasta
                    or intento.actualizado
                    <= ahora - timedelta(
                        seconds=segundos_bloqueo
                    )
                ):
                    intento.intentos_fallidos = 0
                    intento.bloqueado_hasta = None

                try:

                    # Autenticación JWT original.
                    resultado = super().validate(attrs)

                except AuthenticationFailed as exc:

                    intento.intentos_fallidos += 1

                    if (
                        intento.intentos_fallidos
                        >= max_intentos
                    ):

                        intento.bloqueado_hasta = (
                            timezone.now()
                            + timedelta(
                                seconds=segundos_bloqueo
                            )
                        )

                    intento.save()

                    error = exc

                else:

                    # Autenticación correcta.
                    intento.delete()

        # Las excepciones se generan fuera
        # de la transacción para conservar
        # el contador de intentos fallidos.

        if espera is not None:

            raise Throttled(
                wait=espera,
                detail=(
                    'Demasiados intentos fallidos. '
                    'Inténtelo nuevamente más tarde.'
                )
            )

        if error is not None:
            raise error

        return resultado