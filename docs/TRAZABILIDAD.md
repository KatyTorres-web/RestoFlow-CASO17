# Matriz de trazabilidad — CASO-17

## 1. Requerimientos principales

| ID | Requerimiento | Implementación backend | Implementación frontend | Validación |
|---|---|---|---|---|
| RF01 | Mapa interactivo de mesas | MesaView, MesaSerializer | Mesas.jsx, RestaurantFloor.jsx, RestaurantTableSVG.jsx | API y navegador |
| RF02 | Estados Libre, Ocupada y Por cobrar | Mesa, Atencion, MesaSerializer | Mesas.jsx | API y navegador |
| RF03 | Apertura de mesas | MesaView.abrir | Mesas.jsx | Pruebas Django |
| RF04 | Registro de comandas | AtencionView.enviar | Mesas.jsx | API y navegador |
| RF05 | Historial de comandas | ComandaSerializer, AtencionSerializer | Comandas.jsx | Navegador |
| RF06 | Monitor KDS | CocinaView | Cocina.jsx, usePolling.js | API y navegador |
| RF07 | Estados de preparación | Detalle, CocinaView.estado | Cocina.jsx | Pruebas Django y navegador |
| RF08 | Emisión de precuentas | AtencionView.precuenta | Mesas.jsx, Caja.jsx | API y navegador |
| RF09 | División de cuentas | AtencionView.dividir | Caja.jsx | Pruebas Django |
| RF10 | Registro de pagos | AtencionView.pagar | Caja.jsx | Django y Vitest |
| RF11 | Cierre de caja | TurnoView.cerrar | Caja.jsx | Pruebas Django |
| RF12 | Reporte de platos más vendidos | TurnoView.resumen, resumen | Reportes.jsx | Pruebas Django |

## 2. Funcionalidades complementarias

| ID | Funcionalidad | Implementación | Validación |
|---|---|---|---|
| FC01 | Cancelación de atención vacía | AtencionView.cancelar, Mesas.jsx | Django y Postman |
| FC02 | Pagos parciales | AtencionView.pagar, Caja.jsx | Django y Vitest |
| FC03 | Cálculo de vuelto | ResultadoCobroSerializer, pagos.js | Django y Vitest |
| FC04 | Idempotencia de pagos | Pago, AtencionView.pagar | Django y Newman |
| FC05 | Vista previa de pagos | Caja.jsx, pagos.js | Vitest |
| FC06 | Filtrado REST | filters.py, views.py | Django |
| FC07 | Búsqueda y ordenamiento | views.py | Django |
| FC08 | Paginación opcional | pagination.py | Django |
| FC09 | Optimización ORM | models.py, serializers.py, views.py | Inspección de implementación |
| FC10 | Impresión de precuentas | Caja.jsx | Implementación frontend |

## 3. Requerimientos de seguridad

| ID | Requerimiento | Implementación | Validación |
|---|---|---|---|
| RS01 | Autenticación JWT | authentication.py, settings.py | Django |
| RS02 | Renovación de tokens | api.js, urls.py | Implementación de autenticación |
| RS03 | Autorización por roles | views.py, Auth.jsx | Pruebas de permisos |
| RS04 | Bloqueo temporal | IntentoAutenticacion, authentication.py | Django |
| RS05 | Contador regresivo | Login.jsx | Navegador |
| RS06 | Validación de contraseñas | settings.py | Inspección de configuración |
| RS07 | Configuración CORS | settings.py | Comunicación frontend-backend |
| RS08 | Throttling | settings.py | Inspección de configuración |
| RS09 | Protección contra pagos duplicados | Pago, AtencionView.pagar, pagos.js | Django y Newman |

## 4. Requerimientos técnicos

| ID | Requerimiento | Implementación | Validación |
|---|---|---|---|
| RT01 | Aplicación SPA | React, React Router | Navegador |
| RT02 | API REST | Django REST Framework | Django y Postman |
| RT03 | Persistencia de información | PostgreSQL | Migraciones y pruebas |
| RT04 | Contenedorización | Dockerfiles, docker-compose.yml | Contenedores activos |
| RT05 | Documentación API | drf-spectacular | Validación OpenAPI |
| RT06 | Control de versiones | Git y GitHub | Ramas y commits |
| RT07 | Pruebas backend | Django | 41 pruebas aprobadas |
| RT08 | Pruebas frontend | Vitest | 12 pruebas aprobadas |
| RT09 | Despliegue público | Render | Acceso confirmado por el equipo |
| RT10 | Comunicación HTTPS | Render y Axios | Acceso público |
| RT11 | Administración pública | Django Admin, main.jsx | Acceso confirmado por el equipo |

## 5. Evaluación funcional del caso

Flujo requerido:

Abrir mesa → Enviar pedido → Preparar pedido
→ Marcar listo → Emitir precuenta.

El sistema incorpora la totalidad de las operaciones
del flujo requerido, además de división de cuentas,
registro de pagos, liberación de mesa y cierre de caja.

## 6. Resultados de validación

- 41 pruebas automatizadas Django aprobadas.
- 12 pruebas unitarias Vitest aprobadas.
- 53 pruebas automatizadas aprobadas en total.
- Cuatro migraciones aplicadas.
- Compilación frontend satisfactoria.
- Contenedores operativos.
- Especificación OpenAPI validada.
- Flujo integral confirmado por el equipo.
- Despliegue público confirmado por el equipo.

## 7. Alcance de las evidencias

Las pruebas automatizadas respaldan los casos
específicamente evaluados.

La recuperación de pagos ante interrupciones se
ha comprobado mediante reintentos en la API y
respuestas simuladas en el frontend.

La existencia de mecanismos de throttling y
optimización ORM no implica una evaluación
cuantitativa de rendimiento o carga.

El acceso público se encuentra disponible en:

https://restoflow-ucie.onrender.com/