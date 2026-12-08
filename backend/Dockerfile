# ETAPA 1: Construcción de dependencias
FROM python:3.11-slim AS builder

WORKDIR /build

COPY requirements.txt .

RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


# ETAPA 2: Entorno de ejecución
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Crear usuario y grupo sin privilegios root
RUN groupadd --system app && \
    useradd --system --gid app --create-home app

# Copiar las dependencias instaladas
COPY --from=builder /install /usr/local

# Establecer el directorio de trabajo
WORKDIR /app

# Copiar el código fuente
COPY --chown=app:app . .

# Crear directorio de archivos estáticos y asignar permisos
RUN mkdir -p /app/staticfiles && \
    chown -R app:app /app/staticfiles

# Ejecutar la aplicación como usuario no-root
USER app

# Puerto del backend
EXPOSE 8000

# Ejecutar migraciones, archivos estáticos, datos iniciales y servidor
CMD ["sh", "-c", "python manage.py migrate && python manage.py collectstatic --noinput && python manage.py seed_demo && gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 2"]