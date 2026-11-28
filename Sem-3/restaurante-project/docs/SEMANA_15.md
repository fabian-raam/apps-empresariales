# Semana 15 — Seguridad de la API y del panel

La práctica aplica seguridad por capas al restaurante del proyecto y conserva el catálogo de cafetería de la Semana 14. La API exige token por defecto; el listado público de productos de cafetería es una excepción de lectura. Los pagos siguen simulados. No se guardan claves ni tokens en el repositorio.

## Parte 1 — Café Andino

### 1. Amenazas y controles

| Ataque | Qué intenta hacer | CID afectado | Control aplicado |
| --- | --- | --- | --- |
| Inyección SQL | Cambiar una consulta con texto malicioso | Integridad / confidencialidad | Django ORM y serializers; no se concatenan consultas SQL con entrada del usuario. |
| XSS | Ejecutar código en el navegador de otra persona | Confidencialidad / integridad | React escapa texto interpolado como `{producto.nombre}`; no se usa `dangerouslySetInnerHTML`. |
| CSRF | Enviar una acción usando una sesión del navegador | Integridad | La API usa `TokenAuthentication` en una cabecera explícita y no `SessionAuthentication`; el panel Django conserva protección CSRF. |
| Phishing | Engañar a una persona para que entregue su clave | Confidencialidad | Mensajes de acceso y contraseñas nunca se guardan en texto plano; HTTPS es obligatorio en producción. Django no puede impedir que una persona entregue su clave a un sitio falso. |
| IDOR / control de acceso roto | Cambiar un ID de pedido para leer el de otra persona | Confidencialidad | `get_queryset()` limita pedidos y reservas al cliente vinculado a `request.user`; el ID ajeno responde 404. |

Amenaza es una acción que podría causar daño; vulnerabilidad es una debilidad que la permite; riesgo es la posibilidad e impacto de que se aproveche; control es la medida que reduce ese riesgo. Ejemplo: un atacante que prueba IDs de pedidos es la amenaza; listar todos los pedidos sin filtrar es la vulnerabilidad; exponer nombres y compras es el riesgo; filtrar por el usuario en `get_queryset()` es el control.

### 2. Hash de contraseñas

Django crea y verifica contraseñas con su sistema de hash. Ejemplo para la consola:

```python
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password, make_password
from getpass import getpass

User = get_user_model()
clave = getpass("Clave de prueba (no se mostrará): ")
usuario = User.objects.create_user(username="cliente_demo", password=clave)
print(usuario.password)  # cadena de hash PBKDF2, no la clave original
hash_prueba = make_password(clave)
print(check_password(clave, hash_prueba))              # True
print(check_password("incorrecta", hash_prueba))       # False
from django.contrib.auth import authenticate
print(authenticate(username="cliente_demo", password=clave))
print(authenticate(username="cliente_demo", password="incorrecta"))  # None
```

Un hash es de una sola dirección: al iniciar sesión se calcula y compara; no se recupera la clave original. Cifrar es reversible con una clave, por eso no es la técnica para guardar contraseñas.

### 3. Usuario y cliente

`restaurante.Cliente.usuario` y `pedidos.Cliente.usuario` son OneToOne opcionales con `SET_NULL`, agregados mediante migraciones. Así se pueden vincular clientes existentes sin borrar cuentas, y las nuevas reservas/pedidos se asocian a la cuenta autenticada en el servidor. `create_user()` aplica el hash de Django.

Para cuentas locales de prueba, sustituya las contraseñas por valores privados al ejecutar:

```python
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from getpass import getpass

User = get_user_model()
admin = User.objects.create_user(username="admin_panel", password=getpass("Clave privada del admin: "), is_staff=True, is_superuser=True)
operador = User.objects.create_user(username="operador_panel", password=getpass("Clave privada del operador: "))
grupo, _ = Group.objects.get_or_create(name="Operador")
operador.groups.add(grupo)
```

Vincule cada cuenta con su perfil de cliente y genere los dos pedidos por cuenta que pide el ejercicio. Ejecute el código una vez en una base local que ya tenga al menos un producto activo:

```python
from catalogo.models import Producto
from pedidos.models import Cliente as ClienteCafe, DetallePedido, Pedido
from restaurante.models import Cliente as ClienteRestaurante, Persona

producto = Producto.objects.filter(activo=True).first()
for username in ("admin_panel", "operador_panel"):
    usuario = User.objects.get(username=username)
    persona, _ = Persona.objects.get_or_create(
        documento=f"S15-{username}",
        defaults={"nombres": username, "apellidos": "Demo", "telefono": "900000000",
                  "correo": f"{username}@restaurante.example.test"},
    )
    ClienteRestaurante.objects.get_or_create(persona=persona, defaults={"usuario": usuario})
    cliente, _ = ClienteCafe.objects.get_or_create(
        correo=f"{username}@cafeteria.example.test",
        defaults={"nombre": username, "usuario": usuario},
    )
    for _ in range(2):
        pedido = Pedido.objects.create(cliente=cliente)
        DetallePedido.objects.create(
            pedido=pedido, producto=producto, cantidad=1, precio_unitario=producto.precio,
        )
        pedido.total = producto.precio
        pedido.save(update_fields=("total",))
```

El administrador puede ver todos los registros; el operador y el cliente solo ven los vinculados a su usuario. No suba estas cuentas locales ni sus claves.

Para el ejercicio de la cafetería, cree además un `pedidos.Cliente` vinculado a cada usuario y registre dos pedidos por cliente desde el shell. En este proyecto `Pedido` tiene FK a `Cliente`, estado, total decimal y fecha `creado`; cada línea se guarda en `DetallePedido`. No escriba contraseñas en el código del proyecto.

### 4. Login con token

`config/urls.py` registra `POST /api/login/` con `obtain_auth_token`. La app `rest_framework.authtoken` crea la tabla `authtoken_token`. Un login correcto responde 200 y `{ "token": "…" }`; credenciales incorrectas en esta vista responden 400. Las rutas protegidas aceptan `Authorization: Token <token>` y sin ella responden 401.

`GET /api/auth/me/` devuelve el usuario autenticado y el grupo/rol para que React muestre las opciones apropiadas. No devuelve la contraseña ni el token.

### 5. Permisos y datos propios

| Endpoint / perfil | Resultado |
| --- | --- |
| `GET /api/productos/` sin token | Público, 200 |
| Escribir en `/api/productos/` como operador | 403; producto solo lo modifica un usuario staff |
| Escribir en `/api/productos/` como administrador | Permitido si los datos son válidos |
| `/api/platos/`, `/api/categorias/`, `/api/mesas/` sin token | 401 |
| API del restaurante como cliente autenticado | Puede leer; el grupo Operador o staff modifica recursos de gestión |
| `GET /api/reservas/<id-ajeno>/` como cliente | 404; el queryset ya excluyó esa reserva |
| `GET /api/pedidos/<id-ajeno>/` como cliente de cafetería | 404; el queryset está filtrado por `cliente__usuario` |

`restaurante/permissions.py` permite lectura a usuarios autenticados y escritura a staff o al grupo `Operador`. `catalogo/api_views.py` deja leer productos sin token y exige `IsAdminUser` para crear/editar/eliminar. Un `PedidoViewSet` permite leer los pedidos propios; operador y staff pueden ver todos.

### 6. Validación de servidor

`restaurante/serializers.py` rechaza fecha pasada, cantidad fuera de 1–20, mesa con capacidad insuficiente, hora duplicada y campos protegidos (`cliente`, `estado`, `total`) manipulados. `perform_create()` establece `cliente` desde `request.user`. En pedidos, `PedidoCrearSerializer` valida cantidad 1–20, disponibilidad y stock; el total y precio vienen de la base de datos. La actualización condicional de stock con `F()` dentro de `transaction.atomic()` protege también de dos compras simultáneas. Un total enviado por el cliente recibe 400.

Validar solo en React no es suficiente porque se puede llamar la URL directamente con Postman/curl o alterar el JavaScript en el navegador. La regla decisiva vive en el servidor.

### 7. Login React y token

`frontend/src/pages/Login.jsx` envía usuario y contraseña a `/api/login/`, guarda el token en `sessionStorage` y pide el perfil a `/api/auth/me/`. El interceptor de `frontend/src/api.js` añade la cabecera en todas las peticiones. `MisPedidos.jsx` reutiliza la página de pedidos; el backend filtra los resultados por el token. Si recibe 401 borra el token y la aplicación vuelve al login. `App.jsx` muestra a staff y operadores el panel administrativo propio de React (`PanelAdmin.jsx`), que consume platos, reservas y mesas. El formulario crea/edita platos; el botón Eliminar solo aparece a staff y DRF vuelve a bloquear DELETE para operadores. Django Admin queda como herramienta separada, no es el panel React.

`sessionStorage` se elimina al cerrar la pestaña y evita persistencia larga, pero cualquier XSS ejecutado en el mismo origen podría leerlo. Por eso se escapa el texto en React, se evita insertar HTML y se usa HTTPS en producción. Ocultar un botón en React solo mejora la interfaz; DRF vuelve a verificar el permiso en cada solicitud.

### 8. Configuración segura

`config/settings.py` lee `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS` y `DJANGO_CORS_ALLOWED_ORIGINS` desde el entorno. En modo producción exige una clave secreta externa y activa redirección HTTPS, cookies seguras, HSTS de una hora, `nosniff` y `X_FRAME_OPTIONS=DENY`. El backend de correo de consola se limita a desarrollo; en producción se selecciona SMTP. El archivo `.env` se ignora; `.env.example` contiene solo nombres y un marcador, no secretos. Django no carga `.env` automáticamente: Windows PowerShell puede definir las variables así:

```powershell
$env:DJANGO_DEBUG = "False"
$env:DJANGO_SECRET_KEY = "<clave-aleatoria-privada>"
$env:DJANGO_ALLOWED_HOSTS = "mi-dominio.example"
python manage.py check --deploy
```

Verificación realizada con DEBUG=False y clave aleatoria temporal: no hubo errores; quedaron `security.W005` y `security.W021`. W005 avisa que HSTS no incluye subdominios; se mantiene desactivado hasta confirmar que todos los subdominios del dominio real usan HTTPS. W021 avisa que no se habilitó HSTS preload; es intencional hasta contar con dominio HTTPS estable y decidir registrarlo en navegadores. No corresponde activar ninguna opción de dominio en localhost. El backend SMTP requiere credenciales de despliegue para enviar correo, aunque no se usa en este laboratorio.

## Parte 2 — Restaurante La Mesa

### 9. Datos sensibles, controles y perfiles

| Dato/operación | Amenaza | CID | Control y ubicación |
| --- | --- | --- | --- |
| Claves de usuarios | Robo por lectura de base de datos | Confidencialidad | Hash Django `create_user`, tabla `auth_user` |
| Datos personales de clientes | Lectura por IDOR | Confidencialidad | `Cliente.usuario` y queryset de `ReservaViewSet` |
| Reservas | Alterar cliente, estado o capacidad | Integridad | `ReservaReadSerializer`, `perform_create`, validaciones del serializer |
| Platos, mesas y categorías | Edición o borrado por un cliente | Integridad / disponibilidad | `IsAdminOrOperator` en los ViewSets |
| Pedido y total | Cambiar total o comprar sin stock | Integridad / disponibilidad | Pedido serializer/view, total en servidor y `transaction.atomic()` |
| Nombre visible del producto | Ejecutar script en el navegador | Integridad / confidencialidad | JSX de texto escapado, sin `dangerouslySetInnerHTML` |
| Clave secreta y token | Publicación accidental | Confidencialidad | Variables de entorno, `.gitignore`, token guardado solo en `sessionStorage` local |

Perfiles: administrador (`is_staff`; puede acceder al Django Admin y ve todos los pedidos/reservas); operador (grupo `Operador`; puede gestionar platos/categorías/mesas y ver todos los registros operativos); cliente autenticado (lee y crea sus propias reservas/pedidos, pero no gestiona el catálogo ni ve datos de otros clientes).

### 10–13. API, validación y React

La configuración global de DRF exige `TokenAuthentication` e `IsAuthenticated`. `POST /api/login/` crea o devuelve el token. La API de cafetería conserva lectura pública del producto, pero escritura administrativa; las rutas del restaurante requieren autenticación. Las reservas y pedidos filtran por cliente vinculado, excepto perfiles autorizados.

La pantalla Login y `api.js` implementan el flujo React. `MisPedidos.jsx` lista pedidos mediante GET y el servidor filtra por el token. `PanelAdmin.jsx` es el panel propio de React: muestra platos, reservas y mesas, permite alta/edición de platos y solo muestra Eliminar a staff. Al cerrar sesión se elimina token y perfil. El backend aplica los permisos otra vez; Django Admin no se usa como panel.

### 14. Pruebas registradas

| Prueba | Solicitud | Esperado | Obtenido |
| --- | --- | --- | --- |
| Sin token a API protegida | `GET /api/platos/` | 401 | 401, probado |
| Catálogo público | `GET /api/productos/` | 200 | 200, probado |
| Operador intenta crear producto | `POST /api/productos/` | 403 | 403, probado |
| Cliente consulta reserva ajena | `GET /api/reservas/<id-ajeno>/` | 404 | 404, probado |
| Cliente consulta pedido ajeno | `GET /api/pedidos/<id-ajeno>/` | 404 | 404, probado |
| Credencial incorrecta | `POST /api/login/` | Rechazo 400 | 400, probado |
| Cantidad 0 o total alterado | `POST /api/pedidos/crear/` | 400 | 400, probado |
| Reserva con cantidad inválida / total alterado | `POST /api/reservas/` | 400 | 400, probado |
| Pedido válido | `POST /api/pedidos/crear/` | 201 y total recalculado | 201, total calculado desde precio en BD, probado |
| Texto `<script>alert(1)</script>` en nombre | La API devuelve texto; React lo interpolará en `<h2>{producto.nombre}</h2>` | Se ve como texto, sin ejecutar | Código React verificado: JSX escapa expresiones y no se usa `dangerouslySetInnerHTML` |

Las pruebas automatizadas están en `restaurante/test_security.py` y `restaurante/test_api.py`. Comandos ejecutados:

```powershell
$env:DJANGO_SECRET_KEY = "<clave-aleatoria-privada>"
$env:DJANGO_DEBUG = "True"
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
cd frontend
npm.cmd run lint
npm.cmd run build
```

Para desarrollo, use una clave temporal privada en la terminal. Para `check --deploy`, cambie `DJANGO_DEBUG=False`, mantenga una clave privada y establezca los hosts reales en `DJANGO_ALLOWED_HOSTS`. No ejecute el modo producción por HTTP en localhost: `SECURE_SSL_REDIRECT` redirige a HTTPS.

La suite de Django terminó con 36 pruebas correctas. React lint y build terminaron sin errores. `node_modules/`, `dist/`, `.env`, `.env.*` y `db.sqlite3` están ignorados. Repositorio: https://github.com/fabian-raam/apps-empresariales
