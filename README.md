# RestoFlow | CASO-17

Sistema de Comandas Digitales, Cocina (KDS) y Control
de Mesas para Restaurantes.

## 1. Información académica

- Universidad Nacional del Centro del Perú.
- Facultad de Ingeniería de Sistemas.
- Asignatura: Desarrollo de Aplicaciones Web.
- Semestre: IX.
- Caso de estudio: CASO-17 — Gastronomía y Restaurantes.

### Integrantes

| Integrante | Responsabilidad |
|---|---|
| Ramos Tacza Camilda | Desarrollo Frontend |
| Torres Ambrosio Katherine Medally | Desarrollo Backend |

## 2. Descripción del proyecto

RestoFlow es una aplicación web SPA orientada a
digitalizar los procesos operativos de un restaurante,
desde la apertura de mesas y el registro de comandas
hasta la preparación de pedidos, emisión de precuentas,
procesamiento de pagos y cierre de caja.

El sistema integra una interfaz web desarrollada con
React, una API REST implementada con Django REST
Framework y una base de datos PostgreSQL.

## 3. Problemática

Las comandas en papel pueden extraviarse durante
las horas de mayor demanda, ocasionando retrasos
en la preparación de pedidos y el cobro en caja.

RestoFlow centraliza la información operativa y
facilita la comunicación entre meseros, cocina,
caja y administración.

## 4. Objetivo

Desarrollar una aplicación web que permita gestionar
digitalmente las mesas, comandas, preparación de
pedidos, precuentas, pagos y reportes de ventas
de un restaurante.

## 5. Acceso al sistema

- Aplicación web:
  https://restoflow-ucie.onrender.com/

- API REST:
  https://restoflow-api-ru91.onrender.com/api/

- Documentación Swagger:
  https://restoflow-api-ru91.onrender.com/api/docs/

- Django Admin:
  https://restoflow-api-ru91.onrender.com/admin/

- Health Check:
  https://restoflow-api-ru91.onrender.com/health/

## 6. Funcionalidades

### Gestión de mesas

- Mapa interactivo del restaurante.
- Visualización de mesas libres, ocupadas y por cobrar.
- Apertura de mesas.
- Registro del número de comensales.
- Cancelación de atenciones vacías.
- Liberación de mesas después del cobro.

### Gestión de comandas

- Registro digital de pedidos.
- Selección de platos y cantidades.
- Registro de observaciones.
- Envío de comandas a cocina.
- Consulta del historial de comandas.

### Monitor de cocina KDS

- Visualización de pedidos pendientes.
- Actualización periódica de pedidos.
- Control de estados:
  - Pendiente.
  - En preparación.
  - Listo.

### Gestión de caja

- Apertura y cierre de turnos.
- Emisión e impresión de precuentas.
- División de cuentas.
- Pagos exactos y parciales.
- Registro de efectivo, tarjeta, Yape y Plin.
- Vista previa y cálculo definitivo del vuelto.
- Protección contra pagos duplicados.
- Consolidación de ingresos por método de pago.

### Reportes

- Ranking de platos más vendidos por turno.
- Cantidad de platos vendidos.
- Ingresos por método de pago.
- Mesas atendidas.
- Efectivo esperado en caja.

### Seguridad

- Autenticación mediante JWT.
- Renovación de tokens.
- Control de acceso por roles.
- Bloqueo temporal de autenticación.
- Validadores de contraseñas.
- Configuración CORS.
- Limitación de solicitudes mediante throttling.
- Idempotencia de pagos mediante UUID.

### API REST

- Serialización de datos.
- ViewSets y Routers.
- Filtrado de registros.
- Búsqueda y ordenamiento.
- Paginación opcional.
- Documentación OpenAPI y Swagger.

## 7. Tecnologías utilizadas

### Frontend

- React 19.
- JavaScript.
- Vite.
- Tailwind CSS.
- React Router.
- Axios.
- Lucide React.
- Vitest.
- SVG.

### Backend

- Python 3.11.
- Django 5.2.
- Django REST Framework.
- Django Filter.
- Simple JWT.
- drf-spectacular.
- Gunicorn.
- WhiteNoise.

### Base de datos

- PostgreSQL.

### Infraestructura y herramientas

- Docker.
- Docker Compose.
- Nginx.
- Git.
- GitHub.
- Postman.
- Render.

## 8. Arquitectura

RestoFlow utiliza una arquitectura cliente-servidor
organizada en tres componentes:

1. Frontend: interfaz web SPA desarrollada con React.
2. Backend: API REST y reglas de negocio en Django.
3. Base de datos: persistencia mediante PostgreSQL.

La comunicación se realiza mediante solicitudes HTTP
y respuestas JSON, utilizando Axios como cliente HTTP
y tokens JWT para la autenticación.

## 9. Roles del sistema

| Rol | Responsabilidades |
|---|---|
| Administrador | Gestión general y administración de catálogos. |
| Mesero | Gestión de mesas, comandas y precuentas. |
| Cocinero | Consulta y actualización de pedidos en KDS. |
| Cajero | Gestión de turnos, pagos, precuentas y reportes. |

## 10. Estructura del proyecto

```text
RestoFlow/
├── backend/
│   ├── config/
│   ├── restaurant/
│   ├── Dockerfile
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── docs/
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## 11. Requisitos para la ejecución local

- Git.
- Docker Desktop.
- Docker Compose.

La ejecución mediante Docker no requiere instalar
Python, Node.js ni PostgreSQL directamente en el
equipo anfitrión.

## 12. Instalación local

Clonar el repositorio:

```powershell
git clone https://github.com/KatyTorres-web/RestoFlow-CASO17.git
cd RestoFlow-CASO17
```

Crear el archivo de configuración:

```powershell
Copy-Item .env.example .env
```

Configurar las variables de entorno:

```env
DB_NAME=restoflow
DB_USER=restoflow
DB_PASSWORD=CONFIGURAR_CONTRASENA
SECRET_KEY=CONFIGURAR_CLAVE_SECRETA
DEMO_PASSWORD=CONFIGURAR_CONTRASENA_DEMO
```

Construir e iniciar los servicios:

```powershell
docker compose up -d --build
```

Comprobar el estado de los contenedores:

```powershell
docker compose ps
```

## 13. Accesos locales

| Servicio | Dirección |
|---|---|
| Frontend | http://localhost:5173/ |
| Backend | http://localhost:8000/api/ |
| Swagger | http://localhost:8000/api/docs/ |
| Django Admin | http://localhost:8000/admin/ |
| Health Check | http://localhost:8000/health/ |

## 14. Usuarios de demostración

| Usuario | Rol |
|---|---|
| admin | Administrador |
| mesero | Mesero |
| cocina | Cocinero |
| caja | Cajero |

Las credenciales iniciales se configuran mediante
la variable de entorno DEMO_PASSWORD.

Las contraseñas de usuarios existentes se administran
independientemente desde Django.

No se almacenan contraseñas reales ni tokens de
autenticación en el repositorio.

## 15. Pruebas automatizadas

El proyecto cuenta con pruebas automatizadas
para el backend y las funciones del frontend.

### Resultados registrados

| Herramienta | Ejecutadas | Aprobadas |
|---|---:|---:|
| Django | 41 | 41 |
| Vitest | 12 | 12 |
| Total | 53 | 53 |

### Backend

```powershell
docker compose exec backend python manage.py check

docker compose exec backend python manage.py test restaurant

docker compose exec backend python manage.py spectacular --validate --fail-on-warn
```

### Frontend

Con una versión compatible de Node.js instalada:

```powershell
cd frontend
npm ci
npm test
npm run build
cd ..
```

### Postman

La colección de pruebas de la API se encuentra en:

docs/postman_collection.json

Las credenciales y los tokens deben configurarse
localmente antes de utilizar la colección.

## 16. Despliegue

El sistema dispone de dos entornos de ejecución.

### Entorno local

Orquestado mediante Docker Compose:

- Contenedor frontend.
- Contenedor backend.
- Contenedor PostgreSQL.

### Entorno público

Desplegado mediante Render:

- Static Site para el frontend.
- Docker Web Service para el backend.
- PostgreSQL administrado.

El acceso público se realiza mediante HTTPS.

## 17. Trabajo colaborativo

El desarrollo se organizó mediante ramas Git:

- main: rama principal.
- TORRES_AMBROSIO: desarrollo backend.
- RAMOS_TACZA: desarrollo frontend.
- DEPLOY_RENDER: configuración del despliegue.

Los cambios se gestionaron mediante commits y
procesos de integración entre ramas.

## 18. Flujo operativo del CASO-17

1. Apertura de turno.
2. Selección y apertura de mesa.
3. Registro de comanda.
4. Envío de pedido a cocina.
5. Actualización de estados en KDS.
6. Emisión de precuenta.
7. División de cuenta, cuando corresponda.
8. Registro del pago.
9. Liberación de mesa.
10. Consulta de reportes y cierre de caja.

## 19. Documentación complementaria

- [Fases del desarrollo](docs/FASES.md).
- [Matriz de trazabilidad](docs/TRAZABILIDAD.md).
- [Documentación del despliegue](docs/DESPLIEGUE.md).
- [Pruebas y validación](docs/PRUEBAS.md).
- [Especificación OpenAPI](docs/openapi.yml).
- [Colección Postman](docs/postman_collection.json).

## 20. Persistencia de datos

PostgreSQL utiliza el volumen postgres_data en
el entorno local.

Para detener el sistema conservando la información:

```powershell
docker compose down
```

## 21. Alcance

Proyecto académico desarrollado para el CASO-17
de la asignatura Desarrollo de Aplicaciones Web.

Las precuentas emitidas no constituyen comprobantes
fiscales electrónicos. Los métodos de pago permiten
registrar operaciones, sin integrar pasarelas
externas de procesamiento financiero.