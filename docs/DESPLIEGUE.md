# Documentación del despliegue — RestoFlow

## 1. Objetivo

Documentar la infraestructura utilizada para
ejecutar y desplegar RestoFlow, considerando
el entorno local y el entorno público.

## 2. Entorno local

La aplicación se ejecuta mediante tres servicios
orquestados por Docker Compose.

| Servicio | Tecnología | Puerto |
|---|---|---|
| frontend | React y Nginx | 5173 |
| backend | Django y Gunicorn | 8000 |
| db | PostgreSQL 15 | 5432 interno |

El frontend utiliza Nginx para servir los archivos
compilados de React y realizar la comunicación
con el backend mediante un proxy.

PostgreSQL utiliza un volumen persistente
denominado postgres_data.

## 3. Entorno público

RestoFlow fue desplegado mediante Render,
utilizando el repositorio GitHub como origen
del código fuente.

| Componente | Servicio |
|---|---|
| Frontend | Render Static Site |
| Backend | Render Docker Web Service |
| Base de datos | Render PostgreSQL |

Los componentes utilizan configuraciones
independientes del entorno local.

## 4. Direcciones públicas

| Servicio | Dirección |
|---|---|
| Aplicación | https://restoflow-ucie.onrender.com/ |
| API REST | https://restoflow-api-ru91.onrender.com/api/ |
| Swagger | https://restoflow-api-ru91.onrender.com/api/docs/ |
| Django Admin | https://restoflow-api-ru91.onrender.com/admin/ |
| Health Check | https://restoflow-api-ru91.onrender.com/health/ |

## 5. Configuración del frontend

El frontend utiliza la variable de entorno:

```env
VITE_API_URL=https://restoflow-api-ru91.onrender.com/api/
```

Esta variable permite establecer la dirección
del backend público durante la compilación.

Cuando la variable no está configurada, la
aplicación utiliza la ruta relativa /api/
correspondiente al entorno local.

La dirección de Django Admin se adapta al
entorno de ejecución.

## 6. Configuración del backend

El backend obtiene su configuración desde
variables de entorno.

| Variable | Finalidad |
|---|---|
| DB_HOST | Servidor PostgreSQL |
| DB_PORT | Puerto de conexión |
| DB_NAME | Nombre de base de datos |
| DB_USER | Usuario de base de datos |
| DB_PASSWORD | Contraseña de base de datos |
| SECRET_KEY | Clave secreta de Django |
| DEMO_PASSWORD | Contraseña inicial de demostración |
| DEBUG | Modo de depuración |
| ALLOWED_HOSTS | Dominios permitidos |
| CORS_ALLOWED_ORIGINS | Orígenes autorizados |

Configuraciones públicas no confidenciales:

```env
DEBUG=0
ALLOWED_HOSTS=localhost,127.0.0.1,restoflow-api-ru91.onrender.com
CORS_ALLOWED_ORIGINS=https://restoflow-ucie.onrender.com
```

Las credenciales de PostgreSQL y las claves
secretas se gestionan desde Render y no se
publican en el repositorio.

## 7. Comunicación entre componentes

El navegador accede al frontend mediante HTTPS.

React utiliza Axios para enviar solicitudes
a Django REST Framework.

El backend procesa las reglas de negocio y
gestiona las operaciones de persistencia
mediante el ORM de Django.

La autenticación se realiza mediante JWT y
el control de acceso se establece por roles.

## 8. Compilación y publicación

El frontend se compila mediante:

```bash
npm ci
npm run build
```

Los archivos generados en dist se publican
mediante Render Static Site.

El backend utiliza su Dockerfile para construir
la imagen de ejecución e iniciar Gunicorn.

Las rutas de React Router se gestionan mediante
una regla de reescritura hacia index.html.

## 9. Seguridad del despliegue

- Comunicación pública mediante HTTPS.
- Configuración de dominios permitidos.
- Control de orígenes CORS.
- Autenticación mediante JWT.
- Autorización por roles.
- Variables de entorno para credenciales.
- Separación de bases de datos por entorno.
- Desactivación del modo DEBUG.

## 10. Resultados

El equipo confirmó el funcionamiento del
sistema mediante su dominio público, incluyendo
el inicio de sesión y el acceso al panel
de administración Django.

El despliegue permite utilizar la aplicación
desde un navegador web sin instalar las
herramientas de desarrollo localmente.