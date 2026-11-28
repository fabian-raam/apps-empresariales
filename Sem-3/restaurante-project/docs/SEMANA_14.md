# Semana 14 — Modelos, API y pedido de cafetería

La práctica de cafetería usa `catalogo.Producto` y `pedidos.Pedido`. La aplicación anterior sigue usando sus modelos en `restaurante`; los nuevos modelos y endpoints son una tienda/pedido adicional y no reemplazan las tablas ni rutas existentes. El pago es simulado: todavía no hay una pasarela real.

## Parte 1 — Cafetería

### Ejercicio 1 — Componentes

| Componente | Tecnología | Responsabilidad |
| --- | --- | --- |
| Base de datos | SQLite y Django ORM | Persistir categorías, productos, clientes, pedidos, detalles y pagos. |
| Rutas | Django `path()` y DRF `DefaultRouter` | Traducir una URL y método HTTP a una vista/ViewSet. |
| Controladores | DRF `ViewSet` o vista API | Orquestar lectura/validación/operación y devolver una respuesta. Django llama `view` al componente que recibe la solicitud. |
| Vistas de usuario | React pages/components | Mostrar catálogo, listado y detalle, y reaccionar al estado recibido. |
| Pago | Pasarela externa; simulación local | Autorizar el pago y retornar referencia/resultado, sin exponer tarjeta a la tienda. |

En Django, la función denominada “view” es el punto que recibe la solicitud HTTP y decide qué respuesta enviar; por eso cumple el papel de controlador en la arquitectura MVC. React presenta el HTML que antes generaba un template Django. En esta aplicación el frontend es el “template” interactivo y DRF entrega JSON.

### Ejercicio 2 — Categoria y Producto

Los modelos están en `catalogo/models.py`. `Categoria.nombre` se guarda como texto único; `Producto` guarda nombre, `DecimalField` para precio, entero positivo para stock, booleano activo y FK `categoria_id`. La FK usa `PROTECT` para evitar borrar una categoría que todavía tiene productos.

| Campo Django | Tipo SQL aproximado | Nota |
| --- | --- | --- |
| `id` | INTEGER PRIMARY KEY | Autogenerado por Django. |
| `nombre` | VARCHAR | Texto limitado por `max_length`. |
| `precio` | DECIMAL(10,2) | Importe decimal, no float. |
| `stock` | INTEGER | No negativo por `PositiveIntegerField`. |
| `activo` | BOOLEAN | Disponible para listar/venta. |
| `categoria_id` | INTEGER + FOREIGN KEY | Referencia a `catalogo_categoria.id`, con PROTECT. |

### Ejercicio 3 — Migraciones, shell y SQLite

Se ejecutaron:

```powershell
.\.venv\Scripts\python.exe manage.py makemigrations catalogo pedidos
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py shell
```

El shell creó dos categorías (`Bebidas calientes`, `Alimentos`), cinco productos y un cliente de demostración. Los productos son Café americano (6.50, stock 50), Capuchino (9.00, 40), Torta de chocolate (10.50, 5), Jugo de naranja (7.00, 0) y Tostada (4.50, 10). `Producto.objects.all()` equivale conceptualmente a `SELECT * FROM catalogo_producto;`.

Las migraciones `catalogo.0001_initial` y `pedidos.0001_initial` se aplicaron correctamente. `db.sqlite3` continúa ignorada por Git, por lo que los datos locales no se publican.

### Ejercicio 4 — Relaciones y borrado protegido

En `pedidos/models.py` se crearon Cliente, Pedido, DetallePedido y Pago. Pedido y Pago tienen choices para su estado y sus importes usan `DecimalField`.

| Relación | `on_delete` | Motivo |
| --- | --- | --- |
| Producto → Categoría | `PROTECT` | No borrar una categoría con productos asociados. |
| DetallePedido → Producto | `PROTECT` | Conservar el artículo histórico de un pedido. |
| DetallePedido → Pedido | `CASCADE` | Si se elimina un pedido de prueba, sus líneas no quedan huérfanas. |
| Pedido → Cliente | `PROTECT` | Conservar pedidos aunque se intente borrar el cliente. |
| Pago → Pedido | `CASCADE` | El registro de pago simulado depende del pedido. |

Se intentó borrar una categoría con un producto relacionado y Django lanzó `ProtectedError`; la categoría no se eliminó. Los modelos de Pago no guardan PAN ni CVC, solo referencia, monto, estado y fecha.

### Ejercicio 5 — Serializer y ViewSet

`catalogo/serializers.py` define `ProductoSerializer`, que convierte Producto a JSON y ejecuta `validate_precio`; el precio cero o negativo responde 400. `catalogo/api_views.py` define `ProductoViewSet(ModelViewSet)`: expone las operaciones CRUD, usa `SearchFilter` para nombre/categoría y limita los resultados a productos activos. `pedidos/api_views.py` agrega un ViewSet de lectura/búsqueda para pedidos y la vista POST transaccional `crear_pedido`.

### Ejercicio 6 — Router y rutas

`config/urls.py` crea un `DefaultRouter`, registra los ViewSets y publica el router debajo de `/api/`. La ruta adicional `/api/pedidos/crear/` recibe el POST de checkout.

| Método HTTP | Ruta | Acción |
| --- | --- | --- |
| GET | `/api/productos/` | Listar productos activos; acepta `?search=` y `?ordering=`. |
| POST | `/api/productos/` | Crear producto con validación. |
| GET | `/api/productos/{id}/` | Consultar detalle de producto. |
| PUT | `/api/productos/{id}/` | Reemplazar los campos del producto. |
| PATCH | `/api/productos/{id}/` | Actualizar solo algunos campos. |
| DELETE | `/api/productos/{id}/` | Eliminar producto si no hay detalles de pedido que lo protejan. |
| GET | `/api/` | Índice de la API navegable. |
| POST | `/api/pedidos/crear/` | Crear pedido, descontar stock y simular pago. |

### Ejercicio 7 — React catálogo

`frontend/src/pages/ProductosPage.jsx` carga productos con `api.get('productos/')` dentro de `useEffect`, muestra carga/error/lista vacía y genera tarjetas con `map()` y `key={producto.id}`. `ProductoCard.jsx` es el componente hijo reutilizable. Al abrir un producto, `ProductoDetallePage.jsx` consulta `GET /api/productos/{id}/` mediante estado local como ruta `/productos/:id`.

### Ejercicio 8 — Compra y pago

```mermaid
sequenceDiagram
  actor Cliente
  participant React
  participant API as Django REST
  participant DB as ORM / SQLite
  participant PG as Pasarela
  Cliente->>React: Elige productos y cantidades
  React->>API: POST pedido: cliente e items (producto, cantidad)
  API->>DB: valida stock y lee precio guardado
  API->>DB: transaction.atomic: descuenta, crea detalle y total
  API->>PG: En producción envía token y monto
  PG-->>API: referencia y resultado
  Note over API,DB: En este laboratorio el pago se simula como PAGADO
  API-->>React: JSON de pedido, total y pago (201)
```

La vista `crear_pedido` valida la entrada, usa `transaction.atomic()` y descuenta con `F("stock") - cantidad`, condicionado a `stock__gte=cantidad`. El precio se vuelve a leer de la base de datos y el total se suma en Django con Decimal. Si el stock no alcanza, devuelve 400 y se revierte pedido, detalle y descuento. Si alcanza, guarda pedido y detalle, crea `Pago` con referencia `SIMULADO-...`, marca pedido/pago como PAGADO y devuelve 201.

Pruebas manuales del endpoint dentro de una transacción de prueba: con stock suficiente devolvió 201, total S/ 13.00 y stock temporal 50→48; con Jugo de naranja (stock 0) devolvió 400 y stock 0→0. La transacción de prueba externa revirtió el pedido y el descuento de demostración, dejando las existencias iniciales intactas.

En un pago real, React/Django nunca deben recibir ni guardar el número completo de tarjeta ni CVC. Django inicia la operación con la pasarela; la pasarela procesa los datos y devuelve token/referencia y estado. La base de datos puede guardar pedido, monto, referencia, estado y fecha, pero no credenciales de tarjeta.

Se verificaron `npm.cmd run lint` y `npm.cmd run build`.

## Parte 2 — Proyecto integrador

### Ejercicio 9 — Componentes del proyecto

| Componente | Implementación del restaurante |
| --- | --- |
| Modelos principales | Plato, Categoria, Cliente, Reserva y DetalleReserva ya existen en `restaurante/models.py`; la extensión de venta usa Categoria/Producto/Cliente/Pedido/DetallePedido/Pago en las apps nuevas. |
| Serializer y regla | `PlatoSerializer.validate_precio` y `ProductoSerializer.validate_precio` rechazan importes no positivos. |
| ViewSet | `PlatoViewSet` administra platos; `ProductoViewSet` administra catálogo; `PedidoViewSet` lista/detalla pedidos. |
| Ruta API | `/api/platos/`, `/api/productos/`, `/api/pedidos/`, `/api/pedidos/crear/`. |
| Vista React | `ListaPractica` consulta platos; `ProductosPage` y `PedidosPage` consumen catálogo y pedidos, con detalle por estado local. |
| Pago | `Pago` simulado para el ejercicio; una pasarela real se integrará en Semana 16. |

### Ejercicio 10 — Modelos y migraciones

Se implementaron más de tres entidades repartidas en `catalogo` y `pedidos`: Categoria, Producto, Cliente, Pedido, DetallePedido y Pago. Incluyen ForeignKey, OneToOne, detalle y opciones `on_delete` justificadas arriba. Se generaron y aplicaron migraciones, y se crearon datos de prueba en shell sin modificar las tablas existentes de restaurante.

### Ejercicio 11 — Serializer, ViewSet, rutas y reglas

La API usa `ProductoViewSet` con búsqueda y `PedidoViewSet` con búsqueda por cliente, estado o producto. Las rutas se registran mediante el router de `config/urls.py`. El registro con detalle usa `/api/pedidos/crear/`: precio del servidor, control de stock con F(), atomicidad y total Decimal calculado en Django. Se verificaron 201 con stock y 400 sin stock.

### Ejercicio 12 — Listado y detalle React

`ProductosPage` y `ProductoDetallePage` muestran producto/lista y detalle mediante GET, estados de carga/error y navegación local `/productos/:id`. Para el proyecto, `PedidosPage` lista pedidos con búsqueda y `PedidoDetallePage` consulta un pedido en `/pedidos/:id`. La API tiene rutas GET `/api/pedidos/` y `/api/pedidos/{id}/`.

### Ejercicio 13 — Pago en README

El módulo de pago se invoca después de confirmar los productos, el cliente y el total calculado por Django. En producción se envían a la pasarela el monto, identificador del pedido, token seguro y URL de retorno; la pasarela devuelve referencia y resultado. El pedido usa PENDIENTE, PAGADO, ENTREGADO y CANCELADO. Nunca se guardan PAN ni CVC. La integración real queda para la Semana 16.

### Ejercicio 14 — Verificación y publicación

Verificaciones realizadas:

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
cd frontend
npm.cmd run lint
npm.cmd run build
git check-ignore frontend/node_modules frontend/dist
```

`frontend/.gitignore` excluye `node_modules` y `dist`. El README documenta estructura, ejecución, módulos de pago y endpoints. El repositorio es `https://github.com/fabian-raam/apps-empresariales`.

## Estructura agregada

```text
catalogo/
  models.py, serializers.py, api_views.py, migrations/0001_initial.py
pedidos/
  models.py, serializers.py, api_views.py, migrations/0001_initial.py
config/urls.py             # router central + endpoints anteriores
frontend/src/
  components/ProductoCard.jsx
  pages/ProductosPage.jsx, ProductoDetallePage.jsx
  pages/PedidosPage.jsx, PedidoDetallePage.jsx
```

## Conclusiones

Los modelos y migraciones definen cómo se guarda el catálogo, el pedido y su detalle. Los serializers, ViewSets y rutas exponen esos datos por la API. La operación de compra valida precios y existencias en Django, agrupa los cambios en una transacción y mantiene el pago separado para integrar una pasarela real después.
