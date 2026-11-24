# Semana 13 — Diseño y estructura de la tienda

Esta semana es de diseño y organización. No implementa todavía los modelos, pagos ni la API completa de comercio electrónico; la guía los deja para la Semana 14. Las nuevas apps de Django y páginas de React son esqueletos. La app existente `restaurante` conserva por ahora los modelos y endpoints que ya funcionan.

## Parte 1 — Cafetería en línea

### Ejercicio 1 — Tipo de comercio y canales

| Tipo | Quién vende a quién | Ejemplo peruano |
| --- | --- | --- |
| B2C | Una empresa vende directamente a una persona consumidora. | Tambo+ vendiendo productos a sus clientes. |
| B2B | Una empresa vende productos o servicios a otra empresa. | Makro Perú abasteciendo a restaurantes y comercios. |
| C2C | Una persona vende directamente a otra persona mediante una plataforma. | Usuarios que publican y compran productos entre sí en Mercado Libre Perú. |

La cafetería en línea es B2C: el negocio vende bebidas y alimentos directamente al consumidor. La misma API podría atender el sitio web, una aplicación móvil y enlaces o catálogos de redes sociales. M-commerce y social commerce describen desde qué canal o medio se compra; B2C, B2B y C2C describen quién participa en la venta.

### Ejercicio 2 — Módulos y roles

| Módulo | Responsabilidad | Semana prevista |
| --- | --- | --- |
| Catálogo | Consultar productos, categorías, precios e imágenes. | S14 |
| Inventario | Consultar y descontar existencias en el servidor. | S14 |
| Carrito | Mantener temporalmente productos y cantidades elegidas. | S14 |
| Usuarios y roles | Registrar clientes y distinguir visitante, cliente y administrador. | S15 |
| Pedidos | Confirmar el carrito, persistir sus detalles y seguir estados. | S15 |
| Pagos | Enviar el pago a una pasarela y guardar su referencia/resultado. | S15 |
| Panel administrativo | Gestionar catálogo, existencias y pedidos. | S16 |
| Seguridad | Validar permisos, entradas y comunicaciones HTTPS. | S15–S16 |
| Notificaciones | Informar confirmaciones y cambios de estado. | S16 |

| Rol | Qué puede hacer | Pantalla |
| --- | --- | --- |
| Visitante | Explorar catálogo y preparar un carrito. | Catálogo y carrito público. |
| Cliente | Confirmar compras y consultar sus pedidos. | Tienda y cuenta del cliente. |
| Administrador | Administrar productos, stock, pedidos y estados. | Panel administrativo protegido. |

### Ejercicio 3 — Requisitos de la cafetería

Prioridad: P1 es necesaria para la primera versión; P2 puede completarse después.

| ID | Requisito funcional | Prioridad | Criterio de aceptación |
| --- | --- | --- | --- |
| RF01 | El visitante consulta productos disponibles y sus precios. | P1 | El catálogo muestra nombre, precio y disponibilidad de cada producto activo. |
| RF02 | El cliente agrega productos y cantidades al carrito. | P1 | Al agregar una cantidad válida, el carrito muestra producto, cantidad y subtotal. |
| RF03 | El cliente confirma un pedido indicando recojo o entrega. | P1 | El servidor crea un pedido persistente con al menos un detalle y un estado inicial. |
| RF04 | El cliente paga mediante una pasarela externa. | P1 | El pedido guarda la referencia y resultado de la pasarela, no los datos completos de la tarjeta. |
| RF05 | El administrador gestiona catálogo, existencias y estados de pedido. | P1 | Un usuario con rol administrador puede guardar cambios; un visitante recibe 401/403. |

| ID | Requisito no funcional | Prioridad | Criterio de aceptación |
| --- | --- | --- | --- |
| RNF01 | El catálogo debe responder con rapidez bajo carga normal. | P1 | La respuesta GET del catálogo tiene p95 menor o igual a 2 segundos con 50 usuarios concurrentes en la prueba acordada. |
| RNF02 | Las rutas privadas deben controlar el acceso por rol. | P1 | Las pruebas HTTP confirman que un visitante no puede ejecutar operaciones administrativas. |
| RNF03 | La información de pago y cuenta debe viajar protegida. | P1 | En producción se usa HTTPS y la aplicación no almacena número completo de tarjeta ni CVC. |

Un requisito funcional explica qué acción o servicio ofrece el sistema. Uno no funcional define una característica medible de calidad o seguridad. “El sistema debe ser rápido y seguro” se puede separar así: “GET del catálogo tendrá p95 ≤ 2 s con 50 usuarios concurrentes” y “toda ruta de administración rechazará a visitantes con 401/403 y usará HTTPS en producción”.

### Ejercicio 4 — Arquitectura y compra

```mermaid
flowchart LR
  U[Cliente o administrador] --> R[React: pages y components]
  R -->|Axios: HTTP y JSON| API[Django REST Framework: URL, Router y ViewSet]
  API --> S[Serializer: valida y convierte]
  S --> O[Django ORM]
  O --> DB[(SQLite en desarrollo / base de producción)]
  API -->|JSON y código HTTP| R
  API -->|token/referencia de pago| PG[Pasarela de pago]
  PG -->|resultado firmado| API
```

| Paso de compra | React | Django / servicio externo | Estado del pedido |
| --- | --- | --- | --- |
| Explorar | Pide y muestra el catálogo. | Devuelve productos activos y precios. | Aún no existe. |
| Elegir | Mantiene cantidades en el carrito temporal. | No confía en ese carrito como fuente final de precio o stock. | Aún no existe. |
| Confirmar | Envía productos y datos de entrega. | Vuelve a leer precios y valida cantidades y stock. | Pendiente de pago. |
| Pagar | Redirige o usa campos seguros de la pasarela. | Recibe token/referencia y verifica el resultado con la pasarela. | Pagado o pago rechazado. |
| Preparar y entregar | Muestra el seguimiento. | Personal actualiza el estado y se notifica al cliente. | En preparación, listo y entregado; o cancelado. |

El número de tarjeta y el CVC se introducen en la interfaz segura de la pasarela. La tienda recibe un token o una referencia y el resultado; no necesita almacenar esos datos sensibles.

### Ejercicio 5 — Reglas de negocio y errores

| Regla | Dónde se aplica | Error que evita |
| --- | --- | --- |
| El importe definitivo se calcula con el precio vigente en la base de datos, nunca con el precio enviado por el navegador. | Django; React solo presenta una estimación. | Manipular el precio desde DevTools o enviar un total falso. |
| El servidor valida y descuenta el stock de forma atómica al confirmar la compra. | Django; React puede avisar disponibilidad preliminar. | Sobreventa por stock desactualizado o pedidos simultáneos. |
| Los importes monetarios se representan como Decimal en Django, no como float. | Django y base de datos decimal. | Errores de precisión en sumas y pagos. |
| La tienda no guarda número completo de tarjeta ni CVC; conserva el token/referencia de la pasarela. | Pasarela y Django. | Exposición de datos de pago sensibles. |
| El carrito es temporal; el pedido se crea como registro persistente solo al confirmar. | React mantiene el carrito; Django crea el pedido. | Confundir una selección provisional con una compra confirmada. |

El stock no puede controlarse solo en React porque el cliente puede modificar el JavaScript o mandar peticiones directamente. Django debe volver a validar las existencias al recibir la compra.

### Ejercicio 6 — Apps Django de la cafetería

Se ejecutó `manage.py startapp catalogo` y `manage.py startapp pedidos`; ambas apps quedaron registradas en `INSTALLED_APPS`. Son estructuras iniciales vacías, sin modelos ni migraciones de negocio, porque esos modelos se desarrollan en la Semana 14.

Un proyecto Django contiene configuración general, como `settings.py` y `urls.py`. Una app organiza un área funcional reutilizable, como catálogo o pedidos.

### Ejercicio 7 — Estructura React

En `frontend/src` se crearon `components/ProductoCard.jsx` y `pages/ProductosPage.jsx` como archivos base. `components` contiene piezas reutilizables; `pages` contiene pantallas completas; `api.js` centraliza la configuración de Axios. En este repositorio `api.js` ya existía desde la Semana 12 y se reutiliza.

### Ejercicio 8 — Mapa de rutas de cafetería

| Recurso | Ruta API propuesta para S14 | Ruta React propuesta |
| --- | --- | --- |
| Productos | `/api/productos/` | `/productos` |
| Categorías | `/api/categorias/` | `/categorias` |
| Carrito | Estado local; no necesita endpoint para cada cambio | `/carrito` |
| Pedidos | `/api/pedidos/` | `/pedidos` y `/checkout` |

Las rutas de cafetería son diseño para la API que se construirá en la Semana 14, no endpoints que ya existan en este backend. Una ruta API es atendida por Django y devuelve datos; una ruta React elige qué pantalla presenta el frontend. Se ejecutó Django con `runserver` y se verificó la compilación React con `npm.cmd run build`.

## Parte 2 — Proyecto integrador: restaurante

### Ejercicio 9 — Entidad y módulos

El proyecto se plantea como B2C: el restaurante ofrece su menú y servicios directamente a clientes. La operación principal planificada es que un cliente seleccione platos, confirme una reserva/pedido y consulte su estado.

| Elemento | Diseño para el restaurante |
| --- | --- |
| Entidad principal de la operación | `Reserva` (transacción del cliente). |
| Detalle | `DetalleReserva` (plato, cantidad y precio acordado). |
| Módulos | Catálogo/inventario, clientes y roles, carrito, reservas/pedidos, pagos, panel, seguridad y notificaciones. |
| Roles | Visitante (menú), cliente (solicitar y consultar), administrador/personal (gestionar). |
| Regla 1 | Django recalcula el importe con precios guardados en la base de datos. |
| Regla 2 | Django vuelve a comprobar stock y disponibilidad de mesa al confirmar. |
| React | `/platos`, `/clientes`, `/reservas`, `/carrito`, `/admin` (rutas propuestas). |
| API existente | `/api/platos/`, `/api/categorias/`, `/api/mesas/`, `/api/reservas/`. Reservas es actualmente de solo lectura. |

### Ejercicio 10 — Módulos, roles, requisitos y reglas

| Módulo | Función del restaurante |
| --- | --- |
| Catálogo e inventario | Mantener categorías, platos, precio, imagen y existencias. |
| Clientes y roles | Identificar clientes y separar acceso público del administrativo. |
| Carrito y pedidos | Preparar una solicitud y confirmar sus platos y cantidades. |
| Reservas | Asociar cliente, mesa, fecha, hora, estado y detalles. |
| Pagos | Integrar una pasarela futura y guardar solo referencia y resultado. |
| Panel administrativo | Gestionar menú, mesas, reservas y pedidos. |
| Seguridad y notificaciones | Validar permisos y comunicar cambios de estado. |

| Rol | Acciones permitidas | Pantalla |
| --- | --- | --- |
| Visitante | Consultar menú y disponibilidad pública. | Menú. |
| Cliente | Registrar solicitud y ver sus reservas/pedidos. | Menú, carrito y cuenta. |
| Administrador/personal | Gestionar platos, existencias, mesas y estados. | Panel protegido. |

| ID | Requisito funcional | Prioridad | Criterio de aceptación |
| --- | --- | --- | --- |
| RF01 | Consultar platos por categoría. | P1 | El GET devuelve solo los campos documentados y puede filtrar por nombre. |
| RF02 | Crear y editar platos desde el panel. | P1 | Un precio válido se guarda; precio menor o igual a cero devuelve 400. |
| RF03 | Registrar una reserva con cliente y mesa. | P1 | El servidor rechaza fecha/hora duplicada y cantidad que excede capacidad. |
| RF04 | Añadir platos y cantidades a la reserva. | P1 | Cada línea queda relacionada mediante `DetalleReserva` y el total coincide con sus detalles. |
| RF05 | Consultar el estado de una reserva. | P1 | El cliente puede distinguir pendiente, confirmada y cancelada. |

| ID | Requisito no funcional | Prioridad | Criterio de aceptación |
| --- | --- | --- | --- |
| RNF01 | La API debe ser eficiente al listar relaciones. | P1 | La vista de lista usa carga anticipada y no aumenta consultas una por cada fila. |
| RNF02 | Las operaciones administrativas requieren permisos. | P1 | Usuario anónimo/no autorizado recibe 401/403 en las rutas privadas. |
| RNF03 | Los formularios deben ser utilizables en móvil. | P2 | En ancho de 360 px no hay desplazamiento horizontal de la página y los controles siguen visibles. |

| Regla | Validación prevista | Error que evita |
| --- | --- | --- |
| Precio del plato siempre se obtiene y confirma en Django. | Serializer/servicio Django. | Precio manipulado en el cliente. |
| Stock se valida de nuevo antes de registrar el detalle. | Operación transaccional de Django. | Sobreventa. |
| Precio y total usan Decimal. | Modelos y lógica de Django. | Redondeo monetario incorrecto. |
| Los datos de tarjeta permanecen en la pasarela. | Pasarela; Django almacena referencia. | Exposición de tarjeta/CVC. |
| La selección provisional no es aún una reserva/pedido persistente. | React mantiene el carrito; Django crea el registro tras confirmar. | Crear transacciones incompletas por solo navegar. |

### Ejercicio 11 — Arquitectura, flujo y entidades

```mermaid
flowchart LR
  C[Cliente / personal] --> UI[React: páginas y componentes]
  UI -->|Axios HTTP/JSON| URL[Django URL y DRF Router]
  URL --> VS[ViewSet]
  VS --> SER[Serializer y reglas de servidor]
  SER --> ORM[Django ORM]
  ORM --> DB[(SQLite actual)]
  VS -->|JSON + estado HTTP| UI
  VS -. futura referencia/token .-> PAY[Pasarela de pago]
```

Flujo principal: el cliente explora platos; React mantiene una selección provisional; al confirmar, Django vuelve a consultar precios, stock, cliente, mesa, fecha y hora; si son válidos, registra `Reserva` y `DetalleReserva` y devuelve JSON; el personal actualiza el estado; una integración futura con pasarela guardará su referencia y resultado.

| Entidad prevista en S14 | Papel |
| --- | --- |
| `Cliente` | Dueño de la solicitud. |
| `Categoria` | Agrupa el menú. |
| `Plato` | Artículo que se pide. |
| `Mesa` | Recurso reservado. |
| `Reserva` | Entidad principal/transacción. |
| `DetalleReserva` | Detalle con plato, cantidad y precio acordado. |
| `Pago` | Entidad futura para referencia, monto y estado de pasarela. |

Las primeras seis entidades ya existen en la aplicación actual. `Pago` es parte del diseño futuro; no se crea en esta semana.

### Ejercicio 12 — Apps Django del integrador

Se conserva `restaurante`, que actualmente contiene los modelos, vistas y API funcionales. Se agregó `core` como app base y se registraron `catalogo`, `clientes` y `pedidos` como módulos estructurales para organizar la evolución del sistema. No se movieron modelos existentes ni se crearon tablas nuevas; la separación del dominio se hará de forma planificada en S14.

| App | Responsabilidad prevista |
| --- | --- |
| `core` | Funciones compartidas y base común del proyecto. |
| `catalogo` | Categorías, platos e inventario. |
| `clientes` | Perfiles y lógica de clientes. |
| `pedidos` | Flujo de pedido/reserva, detalles y estados. |
| `restaurante` | Implementación existente que mantiene compatibilidad mientras se organiza el dominio. |

Se ejecutó `manage.py check` después de registrar las apps.

### Ejercicio 13 — Estructura React y mapa de rutas

`frontend/src/api.js` ya existía y se conserva. Se crearon `components/ProductoCard.jsx`, `pages/ProductosPage.jsx` y las páginas base `PlatosPage.jsx`, `ClientesPage.jsx` y `ReservasPage.jsx`. Los archivos de páginas son esqueletos: el enrutamiento y las pantallas completas se implementarán en etapas posteriores.

| Recurso | Ruta API | Ruta React propuesta | Estado |
| --- | --- | --- | --- |
| Platos | `/api/platos/` | `/platos` | API existente con CRUD. |
| Categorías | `/api/categorias/` | `/categorias` | API existente con CRUD. |
| Mesas | `/api/mesas/` | `/mesas` | API existente con CRUD. |
| Reservas | `/api/reservas/` | `/reservas` | API actual de solo lectura; escritura queda pendiente. |
| Clientes | `/api/clientes/` | `/clientes` | API futura; hoy se gestiona con vistas Django. |
| Pagos | `/api/pagos/` | `/pagos` | Futuro, depende de la integración de pago. |

### Ejercicio 14 — Verificación y publicación

La configuración se verificó con:

```powershell
.\.venv\Scripts\python.exe manage.py check
cd frontend
npm.cmd run lint
npm.cmd run build
```

`frontend/.gitignore` excluye `node_modules/` y `dist/`. El README resume el diseño, las carpetas y las rutas. El commit/push se realiza al publicar la entrega.

## Estructura agregada

```text
restaurante-project/
├── core/                 # base compartida
├── catalogo/             # módulo estructural
├── clientes/             # módulo estructural
├── pedidos/              # módulo estructural
├── restaurante/          # aplicación funcional existente
├── config/settings.py    # apps registradas
└── frontend/src/
    ├── api.js            # Axios existente
    ├── components/
    │   └── ProductoCard.jsx
    ├── pages/
    │   ├── ProductosPage.jsx
    │   ├── PlatosPage.jsx
    │   ├── ClientesPage.jsx
    │   └── ReservasPage.jsx
    └── practica/         # práctica Axios de Semana 12
```

## Conclusiones

La Semana 13 organiza el diseño antes de ampliar el sistema: define quién usa la tienda, qué módulos y reglas se necesitan, cómo viajan los datos y qué rutas tendrá cada capa. En el código se agregaron esqueletos de apps Django y páginas React, mientras la implementación funcional existente permanece disponible para continuar en la Semana 14.
