# Sistema de reservas de restaurante

Proyecto Django de reservas de restaurante, ampliado en la Semana 4 con relaciones uno a uno, uno a muchos y muchos a muchos mediante un modelo intermedio con CRUD propio.

En Semana 5 se personaliza Django Admin para gestionar los diez modelos existentes y editar las tres relaciones desde una reserva. No se agregan modelos ni migraciones nuevas.

Guia de respuestas y capturas de la Semana 5: [docs/SEMANA_5.md](docs/SEMANA_5.md). Guia de herencia, filtros, includes y evidencias de la Semana 6: [docs/SEMANA_6.md](docs/SEMANA_6.md).

Guia de la API REST de la Semana 8: [docs/SEMANA_8.md](docs/SEMANA_8.md). La API usa Django REST Framework, serializers con validacion, ViewSets, un router, filtros y respuestas JSON para platos, categorias, mesas y reservas.

Guia de React y Vite de la Semana 9: [docs/SEMANA_9.md](docs/SEMANA_9.md). El frontend esta en `frontend/`; usa arreglos de ejemplo con la forma de la API, practica JSX, condiciones, listas y relaciones anidadas. Todavia no consume la API.

Guia de Ajax con Axios de la Semana 12 (Parte 1): [docs/SEMANA_12_PARTE_1.md](docs/SEMANA_12_PARTE_1.md). La práctica consume la API de platos con GET, POST, PATCH y DELETE, búsqueda y estados de carga/error.

Diseño y estructura de la Semana 13: [docs/SEMANA_13.md](docs/SEMANA_13.md). Incluye análisis B2C/B2B/C2C, módulos, roles, requisitos, reglas de negocio, arquitectura, flujo de compra y mapas de rutas.

Guia ORM avanzado de la Semana 7: [docs/SEMANA_7.md](docs/SEMANA_7.md). Incluye una operacion transaccional de reservas que descuenta `Plato.existencias`, reportes con `aggregate()`/`annotate()`, un `ReservaQuerySet` reutilizable y medicion de consultas para las relaciones del listado de platos. La migracion `0004` agrega existencias; no se incorporan dependencias nuevas. Los datos de evidencia se pueden generar con `manage.py cargar_demo_semana7`.

Repositorio: https://github.com/fabian-raam/apps-empresariales

Carpeta del proyecto: `Sem-3/restaurante-project`.

## Integrantes y división del trabajo

Los diez requisitos originales de la Semana 3 se distribuyeron en cinco para cada integrante. La tabla conserva ese reparto previo.

| Integrante | Requisito | Funciones en `restaurante/views.py` |
| --- | --- | --- |
| Oscar Eneque | 1. Registrar clientes con nombre, teléfono y correo electrónico. | `cliente_crear` |
| Oscar Eneque | 2. Listar y actualizar los clientes registrados. | `cliente_lista`, `cliente_editar` |
| Oscar Eneque | 3. Registrar mesas con número, capacidad y disponibilidad. | `mesa_crear` |
| Oscar Eneque | 4. Listar, actualizar y eliminar mesas. | `mesa_lista`, `mesa_editar`, `mesa_eliminar` |
| Oscar Eneque | 6. Listar reservas mostrando cliente, mesa, fecha, hora y cantidad de personas. | `reserva_lista` |
| Fabian Ramirez | 5. Registrar reservas asociadas con un cliente y una mesa. | `reserva_crear` |
| Fabian Ramirez | 7. Actualizar y cancelar reservas. | `reserva_editar`, `reserva_cancelar` |
| Fabian Ramirez | 8. Registrar, listar, actualizar y eliminar categorías del menú. | `categoria_crear`, `categoria_lista`, `categoria_editar`, `categoria_eliminar` |
| Fabian Ramirez | 9. Registrar platos con categoría, nombre y precio. | `plato_crear` |
| Fabian Ramirez | 10. Listar, actualizar y eliminar platos. | `plato_lista`, `plato_editar`, `plato_eliminar` |

Cada integrante se encarga también de los formularios, rutas, plantillas y pruebas correspondientes a sus requisitos. La configuración del proyecto, los modelos compartidos, el README y las dependencias se revisan entre ambos.

## Problemática y usuarios

El registro manual de mesas, clientes y horarios puede causar reservas duplicadas y errores de capacidad. Este sistema centraliza las reservas y permite consultar el menú por categoría.

- Clientes: personas que reservan mesas y consultan el menú.
- Administradores y personal del restaurante: gestionan clientes, mesas, reservas y platos.
- Superusuarios de Django: gestionan los diez modelos registrados en `/admin/`.

Las pantallas del ejercicio son de acceso público y no implementan autenticación por roles. El modelo Administrador representa datos del personal; registrarlo no crea una cuenta de Django ni concede acceso al Admin.

## Requisitos funcionales

- Navegación a las secciones originales, al menú y a los detalles de reserva.
- Crear, listar, editar y eliminar detalles de reserva, seleccionando reserva y plato e indicando cantidad y precio unitario.
- Mostrar la ficha y las solicitudes de cada reserva, y los pedidos asociados a cada plato. Fichas y solicitudes se gestionan desde Django Admin, individualmente o dentro de la reserva.
- Crear, listar, editar y eliminar clientes, administradores, mesas, reservas, categorías y platos. Persona se guarda internamente desde los formularios de cliente y administrador; no tiene una sección independiente en la web.
- Registrar y editar Persona junto con Cliente o Administrador con guardados consecutivos. No se selecciona una Persona preexistente en esos formularios.
- Validar documento y correo únicos, estados de reserva, cantidad positiva y capacidad de mesa.
- Ofrecer solo mesas disponibles al crear reservas. Al editar, también se admite la mesa actual para poder gestionar una reserva cuya mesa haya dejado de estar disponible.
- Impedir reservas duplicadas por mesa, fecha y hora tanto en formularios como mediante restricción de base de datos.
- Cancelar reservas conservando su registro. Se respeta la restricción original: una reserva cancelada también ocupa su combinación mesa/fecha/hora. Para reutilizarla, editar el registro existente o eliminarlo explícitamente.
- Confirmar eliminaciones; únicamente POST modifica o elimina datos y todos los formularios POST incluyen CSRF. Las confirmaciones originales muestran reservas o platos relacionados, pero no enumeran todos los nuevos registros dependientes.
- Consultar todos los platos agrupados o filtrados por categoría. Los platos siempre están disponibles, incluso si su categoría está marcada como inactiva; `img_url` es opcional.
- Interfaz reutilizable en español, con CSS adaptable a dispositivos móviles.

## Entidades y relaciones

| Entidad | Relaciones |
| --- | --- |
| Persona | Datos personales; documento y correo únicos |
| Cliente | OneToOne con Persona |
| Administrador | OneToOne con Persona y fecha de contratación |
| Mesa | Número único, capacidad y disponibilidad |
| Reserva | ForeignKey con Cliente y Mesa; fecha, hora, cantidad y estado |
| Categoria | Nombre único y estado activa |
| Plato | ForeignKey con Categoria; nombre, precio e imagen opcional |
| FichaReserva | OneToOne con Reserva; ocasión y observaciones opcionales |
| SolicitudReserva | ForeignKey con Reserva; descripción y estado de atención |
| DetalleReserva | ForeignKey con Reserva y Plato; cantidad y precio unitario acordado |

El modelo ampliado tiene diez entidades. `Reserva.platos` utiliza `ManyToManyField(through="DetalleReserva", related_name="reservas")`.

La relación 1:1 permite que una reserva tenga como máximo una ficha opcional, separando la información complementaria del registro principal. Se accede con `reserva.ficha`.

La relación 1:N permite registrar varias solicitudes de atención para una reserva. Cada solicitud pertenece a una sola reserva; se consultan con `reserva.solicitudes.all()`.

La relación N:M permite incluir varios platos en una reserva y repetir un plato en distintas reservas. La cantidad y el precio acordado pertenecen al pedido concreto; el precio guardado no cambia al actualizar el menú. `reserva.detalles.all()` y `plato.detalles_reserva.all()` recorren el modelo intermedio. Se impiden platos duplicados en una reserva, cantidades menores que uno y precios negativos.

Se conservan las relaciones CASCADE originales: eliminar Persona elimina sus roles y las reservas del cliente; eliminar Cliente o Mesa elimina sus reservas; eliminar Categoria elimina sus platos. Eliminar un Cliente o Administrador conserva su Persona. Las nuevas relaciones también usan CASCADE: eliminar una reserva elimina su ficha, solicitudes y detalles; eliminar un plato elimina sus detalles. Eliminar un detalle conserva la reserva y el plato.

`reserva_lista` usa `select_related("cliente__persona", "mesa", "ficha")` y `prefetch_related("solicitudes")`. `plato_lista` usa `select_related("categoria")` y `prefetch_related("detalles_reserva__reserva")`. Las plantillas muestran acceso directo, acceso inverso y los atributos del modelo intermedio.

Los formularios y Django Admin ejecutan las validaciones del modelo. Al escribir directamente desde scripts con ORM, llamar a `full_clean()` antes de `save()` para validar reglas como la capacidad; `save()` no lo ejecuta automáticamente. La base de datos protege además el horario único, los estados válidos y la cantidad positiva.

## Instalación y ejecución (PowerShell)

### Administracion de Semana 5

Todos los modelos se registran explicitamente con `admin.site.register(Modelo, ModeloAdmin)` en `restaurante/admin.py`.

| Modelo | Columnas principales | Busqueda | Filtros |
| --- | --- | --- | --- |
| Persona | ID, nombres, apellidos, documento, telefono, correo | Nombre, apellido, documento, correo | Fecha de registro |
| Cliente | ID, persona | Nombre, apellido, documento | Ninguno |
| Administrador | ID, persona, contratacion | Nombre, apellido, documento | Contratacion |
| Mesa | ID, numero, capacidad, disponible | Numero | Disponible, capacidad |
| Categoria | ID, nombre, activa | Nombre | Activa |
| Plato | ID, nombre, categoria, precio | Nombre y categoria | Categoria |
| Reserva | ID, cliente, mesa, fecha, hora, cantidad, estado | Nombre, apellido y documento del cliente | Estado, fecha, mesa |
| FichaReserva | ID, reserva, ocasion, observaciones | Ocasion, observaciones, nombre del cliente | Ninguno |
| SolicitudReserva | ID, reserva, descripcion, atendida | Descripcion y nombre del cliente | Atendida |
| DetalleReserva | ID, reserva, plato, cantidad, precio unitario | Plato, nombre y apellido del cliente | Plato, estado de reserva |

`ReservaAdmin` incluye `FichaReservaInline` (`StackedInline`, maximo una ficha), `SolicitudReservaInline` (`TabularInline`, descripcion y atendida) y `DetalleReservaInline` (`TabularInline`, plato, cantidad y precio unitario). El campo N:M con `through` se gestiona desde el modelo intermedio. Los selectores relacionados tienen autocompletado y los listados usan `list_select_related` para consultar sus relaciones.

El panel reutiliza los modelos, validaciones, ORM y plantillas de Django. Proporciona autenticacion, permisos, busquedas, filtros y formularios para el personal. Las paginas del cliente final, el menu publico y los flujos particulares del restaurante siguen utilizando vistas y plantillas propias. El encabezado del panel se personaliza con `site_header`, `site_title` e `index_title`.

Crear un superusuario en una instalacion nueva con `manage.py createsuperuser`. La cuenta local de demostracion y SQLite no se publican en GitHub. Un usuario normal no tiene acceso al panel; un usuario staff necesita permisos sobre los modelos.

### Ejecutar el proyecto

Probado con Python 3.14.4 y Django 6.1.1. Desde esta carpeta, usar el entorno `.venv` existente:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py makemigrations
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py showmigrations
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe manage.py runserver 8010
```

En una copia nueva sin entorno virtual, crearlo primero con `py -3.14 -m venv .venv`.

Abrir http://127.0.0.1:8010/. Para acceder a Django Admin, crear una cuenta:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

Se utiliza SQLite (`db.sqlite3`), que no debe borrarse para actualizar el sistema. La migración `0001_initial` se conserva y `0002_reserva_reserva_cantidad_positiva` agrega la restricción de cantidad mayor que cero. Si otra instalación tiene reservas con cantidad cero, deben corregirse antes de aplicar esa migración. `0003_detallereserva_reserva_platos_fichareserva_and_more` incorpora las tres nuevas entidades, la relación N:M y las restricciones de DetalleReserva. Idioma: español; zona horaria: America/Lima. La configuración actual corresponde a desarrollo local.

Las versiones de `requirements.txt` coinciden con los paquetes del entorno local. La Semana 8 incorpora Django REST Framework para serializers, ViewSets, routers y la API navegable.

### Frontend React (Semana 9)

Desde `restaurante-project/frontend`, instalar dependencias con `npm.cmd install` y ejecutar `npm.cmd run dev`. Para validar y compilar: `npm.cmd run lint` y `npm.cmd run build`. Consultar [docs/SEMANA_9.md](docs/SEMANA_9.md) para la explicación de ejercicios y capturas.

### Práctica Ajax (Semana 12, Parte 1)

Ejecutar Django desde la raíz con `.\.venv\Scripts\python.exe manage.py runserver 8010` y React desde `frontend` con `npm.cmd run dev`. Abrir `http://localhost:5173/` y pulsar “Abrir práctica Semana 12 (API)”. CORS permite el origen local de Vite. La instancia Axios usa `http://127.0.0.1:8010/api/` por defecto; se puede cambiar con `VITE_API_URL`. La práctica usa `/api/platos/` y `/api/categorias/`. Ver [docs/SEMANA_12_PARTE_1.md](docs/SEMANA_12_PARTE_1.md).

## Diseño de comercio electrónico (Semana 13)

El proyecto se prepara como una solución B2C de restaurante: el negocio ofrece el menú y servicios a sus clientes. La Semana 13 definió el diseño y creó estructuras base; en la Semana 14 se agregaron modelos, migraciones, API de catálogo/pedidos y páginas React para el flujo de compra de demostración. La aplicación original continúa en `restaurante`.

### Módulos y roles

Los módulos previstos son catálogo e inventario, clientes y roles, carrito, reservas/pedidos, pagos con pasarela, panel administrativo, seguridad y notificaciones. La planificación por etapas, las tablas de roles y los criterios de aceptación están en [docs/SEMANA_13.md](docs/SEMANA_13.md).

| Rol | Acceso previsto |
| --- | --- |
| Visitante | Consultar el menú y preparar un carrito temporal. |
| Cliente | Confirmar una solicitud y consultar sus reservas/pedidos. |
| Administrador/personal | Gestionar platos, stock, mesas y estados desde el panel. |

### Requisitos y reglas principales

Requisitos funcionales: RF01 consultar platos por categoría y mostrar precio/disponibilidad; RF02 agregar productos/cantidades al carrito y mostrar subtotal; RF03 confirmar una reserva/pedido con al menos un detalle; RF04 procesar el pago mediante una pasarela y guardar su referencia; RF05 permitir que el personal administre menú, stock y estados. Criterios: el catálogo lista productos activos; una reserva confirmada tiene detalles persistentes; el pago guarda token/resultado; las rutas privadas devuelven 401/403 a quien no tenga permiso.

Requisitos no funcionales verificables: (1) GET de catálogo con p95 ≤ 2 segundos para 50 usuarios concurrentes; (2) operaciones administrativas protegidas por permisos, verificadas con respuestas 401/403; (3) formulario utilizable a 360 px de ancho sin desplazamiento horizontal de página y con HTTPS en producción.

| Regla de negocio | Aplicación |
| --- | --- |
| El precio final se vuelve a leer de la base de datos. | Django valida; React solo muestra una estimación. |
| El stock se comprueba y descuenta en el servidor. | Django; nunca solo React. |
| Los importes usan Decimal, no float. | Modelos y lógica del servidor. |
| Los datos completos de tarjeta/CVC no se guardan. | Pasarela externa; Django conserva la referencia/token. |
| El carrito es temporal y el pedido se persiste al confirmar. | React mantiene el carrito; Django crea el pedido. |

### Arquitectura y rutas

```mermaid
flowchart LR
  Usuario --> React[React: páginas y componentes]
  React -->|Axios / HTTP / JSON| API[Django REST Framework]
  API --> Serializer[Serializer y validación]
  Serializer --> ORM[Django ORM]
  ORM --> DB[(SQLite)]
  API --> React
  API -. token futuro .-> Pago[Pasarela de pago]
```

| Recurso | Ruta de API | Ruta React propuesta |
| --- | --- | --- |
| Platos | `/api/platos/` (actual) | `/platos` |
| Categorías | `/api/categorias/` (actual) | `/categorias` |
| Mesas | `/api/mesas/` (actual) | `/mesas` |
| Reservas | `/api/reservas/` (actual, lectura) | `/reservas` |
| Productos cafetería | `/api/productos/` (actual) | `/productos` |
| Pedidos cafetería | `/api/pedidos/`, POST `/api/pedidos/crear/` (actual) | `/pedidos`, `/pedidos/:id` |
| Clientes | `/api/clientes/` (futura) | `/clientes` |
| Pagos | Pago simulado dentro de POST `/api/pedidos/crear/` | Se muestra dentro del detalle de pedido |

Las rutas de React se representan mediante estado local; no se instaló React Router. El endpoint existente de reservas continúa siendo solo de lectura.

### Estructura preparada

En Django, `catalogo` contiene Categoria y Producto; `pedidos` contiene Cliente, Pedido, DetallePedido y Pago; `restaurante` conserva sus modelos y endpoints anteriores. En React, `ProductosPage`/`ProductoDetallePage` muestran el catálogo y `PedidosPage`/`PedidoDetallePage` muestran pedidos. `src/api.js` centraliza Axios. Las apps `core` y `clientes` siguen como estructura base para futuras ampliaciones.

```text
restaurante-project/
├── config/                 # configuración del proyecto Django
├── core/ catalogo/ clientes/ pedidos/ restaurante/
└── frontend/src/
    ├── api.js
    ├── components/ProductoCard.jsx
    ├── pages/ProductosPage.jsx, ProductoDetallePage.jsx
    ├── pages/PedidosPage.jsx, PedidoDetallePage.jsx
    └── practica/           # ejercicios React de semanas 12–13
```

### Implementación Semana 14

Las migraciones `catalogo.0001_initial` y `pedidos.0001_initial` crean tablas sin reemplazar las de `restaurante`. Se ejecutan con `.\.venv\Scripts\python.exe manage.py migrate`. La API expone `/api/productos/` (CRUD y búsqueda), `/api/pedidos/` (lista/detalle y búsqueda) y `POST /api/pedidos/crear/` (compra transaccional con stock y pago simulado).

Para iniciar Django: `.\.venv\Scripts\python.exe manage.py runserver 8010`. Para React: entrar en `frontend` y ejecutar `npm.cmd run dev`; abrir `http://localhost:5173/` y elegir “Catálogo cafetería Semana 14” o “Pedidos del proyecto”.

El módulo de pago real se implementará en Semana 16. La cafetería de práctica simula un pago marcado PAGADO y conserva una referencia, monto y estado. En una pasarela real se envía el monto/identificador/token; nunca se guarda el número completo de tarjeta ni CVC. Los pedidos contemplan PENDIENTE, PAGADO, ENTREGADO y CANCELADO.

Guía detallada de ejercicios, relaciones, reglas y flujo: [docs/SEMANA_14.md](docs/SEMANA_14.md).

## URLs principales

| Página | Ruta |
| --- | --- |
| Inicio | `/` |
| Menú | `/menu/` |
| Filtro de menú | `/menu/?categoria=1` |
| Clientes | `/clientes/` |
| Administradores | `/administradores/` |
| Mesas | `/mesas/` |
| Reservas | `/reservas/` |
| Categorías | `/categorias/` |
| Platos | `/platos/` |
| Detalles de reserva | `/detalles/` |
| Operacion transaccional | `/reservas/operacion/` |
| Reportes ORM | `/reportes/` |
| API navegable | `/api/` |
| API de platos | `/api/platos/` |
| API de reservas (solo lectura) | `/api/reservas/` |
| Django Admin | `/admin/` |

Cada entidad ofrece `crear/`, `<id>/editar/` y `<id>/eliminar/` bajo su ruta. Cancelación: `/reservas/<id>/cancelar/`. Los nombres siguen `restaurante:<entidad>_lista`, `_crear`, `_editar`, `_eliminar`; la cancelación usa `restaurante:reserva_cancelar`.

## Verificación

Las pruebas cubren CRUD de las seis secciones, creación y edición de Persona con sus roles, rechazo de formularios inválidos, duplicados, capacidad, estados, mesas disponibles, cancelación, eliminación en cascada, filtros del menú, formularios precargados, errores 404 y protección CSRF. Django crea una base temporal para las pruebas y conserva la base de desarrollo.

Se añadieron dos pruebas para DetalleReserva: creación, consulta, edición de cantidad y precio, eliminación sin borrar reserva ni plato, CSRF y rechazo de valores inválidos y duplicados. Ejecutar `manage.py test` para verificar el estado actual antes de publicar.

Semana 5 agrega pruebas en `restaurante/test_admin.py` para el registro, Inlines, búsquedas, filtros y acceso. `restaurante/test_api.py` cubre serializers, validación, CRUD HTTP, relaciones anidadas, filtros y consultas optimizadas. La suite completa contiene 30 pruebas y usa una base SQLite temporal, sin borrar los datos de desarrollo.

Los archivos principales son `restaurante/models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, `tests.py`, las plantillas de `restaurante/templates/restaurante/` y `restaurante/static/restaurante/estilos.css`.

## Cómo leer el código del curso

Las vistas y rutas están escritas explícitamente para cada entidad. Por ejemplo, para clientes:

1. `restaurante/urls.py` conecta `/clientes/crear/` con `cliente_crear`.
2. `cliente_crear` en `restaurante/views.py` muestra los formularios cuando recibe GET y valida y guarda los datos cuando recibe POST.
3. `PersonaForm`, definido en `restaurante/forms.py`, recoge los datos del cliente. Al crear, se guarda la Persona y se crea el Cliente con dos instrucciones consecutivas. Al editar, solo se guarda la Persona.
4. Después de guardar, se redirige a `cliente_lista`, que consulta los clientes y muestra `cliente_lista.html`.
5. `cliente_editar` carga los datos personales con `instance=cliente.persona`; `cliente_eliminar` muestra la confirmación y solo elimina al recibir POST.

Las otras entidades siguen el mismo patrón con sus propias funciones. No se utiliza un diccionario `SECCIONES` ni se generan rutas automáticamente. Cada listado escribe directamente sus columnas y campos en HTML. Se comparten `base.html`, `lista.html`, `form.html` y `confirmar.html` para reutilizar la presentación.

En Semana 6, los listados reutilizan `base.html` mediante herencia. El parcial `_acciones_crud.html` comparte los enlaces de edición y eliminación, y los filtros `date`, `upper` y `floatformat` dan formato a datos existentes. Los valores siguen protegidos por el autoescape predeterminado de Django. No se agregaron dependencias; ver [docs/SEMANA_6.md](docs/SEMANA_6.md) para respuestas y guía de capturas.

La operación nueva de Semana 7 guarda una reserva, el detalle del plato y el descuento de existencias dentro de `transaction.atomic()`. Las otras vistas CRUD conservan su flujo original. Si falla el registro de la reserva, el descuento se revierte junto con los registros relacionados.

## Implementación Semana 15 — seguridad

La API usa `TokenAuthentication` y `IsAuthenticated` por defecto. Inicia sesión con `POST /api/login/` y consulta el perfil con `GET /api/auth/me/`. React envía `Authorization: Token ...` desde un interceptor; el token queda en `sessionStorage` y se borra ante un 401 o al cerrar sesión. El token no se guarda en el repositorio.

`/api/productos/` mantiene lectura pública, pero solo staff puede crear, editar o borrar productos. Las APIs del restaurante requieren autenticación; staff y grupo `Operador` pueden gestionar platos, categorías y mesas. Los clientes solo consultan sus propias reservas y pedidos; acceder a un ID ajeno devuelve 404. El servidor vincula una reserva al usuario autenticado, calcula el total del pedido y valida cantidades, stock, fecha, capacidad y campos protegidos.

| Prueba de seguridad | Solicitud | Resultado esperado | Resultado verificado |
| --- | --- | --- | --- |
| Sin token a API protegida | `GET /api/platos/` | 401 | 401 |
| Lectura pública de productos | `GET /api/productos/` | 200 | 200 |
| Operador intenta escribir producto | `POST /api/productos/` | 403 | 403 |
| Cliente pide una reserva ajena | `GET /api/reservas/<id>/` | 404 | 404 |
| Cliente pide un pedido ajeno | `GET /api/pedidos/<id>/` | 404 | 404 |
| Cantidad inválida o total alterado | `POST /api/pedidos/crear/` | 400 | 400 |
| Texto `<script>alert(1)</script>` en nombre | React muestra el texto | No ejecutar script | JSX usa interpolación de texto y no `dangerouslySetInnerHTML` |

`DEBUG`, `SECRET_KEY` y `ALLOWED_HOSTS` se obtienen de `DJANGO_DEBUG`, `DJANGO_SECRET_KEY` y `DJANGO_ALLOWED_HOSTS` del entorno. El origen CORS también se configura con `DJANGO_CORS_ALLOWED_ORIGINS`. En producción se activan redirección HTTPS, cookies seguras y HSTS. Para la verificación segura en PowerShell, defina esas variables antes de ejecutar `python manage.py check --deploy`; consulte los nombres de ejemplo en `.env.example` (Django no carga automáticamente ese archivo). Las advertencias de HSTS para subdominios y preload se dejan hasta confirmar HTTPS en todos los subdominios y disponer de un dominio público estable.

El panel administrativo del proyecto es `frontend/src/pages/PanelAdmin.jsx`, desarrollado en React y conectado a la API; Django Admin sigue separado. Staff y el grupo Operador pueden crear/editar platos y consultar reservas/mesas; solo staff ve y puede ejecutar la eliminación. La API impone estos mismos permisos aunque se omita o manipule la interfaz.

Para desarrollo local, defina una clave temporal antes de iniciar Django (no use una clave de producción en esta terminal):

```powershell
$env:DJANGO_DEBUG = "True"
$env:DJANGO_SECRET_KEY = (& .\.venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
$env:DJANGO_ALLOWED_HOSTS = "localhost,127.0.0.1"
.\.venv\Scripts\python.exe manage.py runserver 8010
```

Las credenciales locales se crean con `create_user()` y se asocian al modelo Cliente mediante `usuario`; nunca agregue claves reales, tokens ni `.env` al repositorio. `node_modules/`, `dist/` y la base SQLite local están ignorados por Git. Guía y ejercicios: [docs/SEMANA_15.md](docs/SEMANA_15.md).
