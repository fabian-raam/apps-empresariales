from datetime import time, timedelta
from secrets import token_urlsafe

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from catalogo.models import Categoria as CategoriaCafe, Producto
from pedidos.models import Cliente as ClienteCafe, Pedido
from .models import Categoria, Cliente, Mesa, Persona, Plato, Reserva


class SeguridadApiTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.admin_password = token_urlsafe(32)
        self.operador_password = token_urlsafe(32)
        self.cliente_password = token_urlsafe(32)
        self.otro_password = token_urlsafe(32)
        self.admin = User.objects.create_user(
            username="admin-security", password=self.admin_password,
            is_staff=True, is_superuser=True,
        )
        self.operador = User.objects.create_user(
            username="operador-security", password=self.operador_password,
        )
        self.grupo_operador, _ = Group.objects.get_or_create(name="Operador")
        self.operador.groups.add(self.grupo_operador)
        self.cliente_user = User.objects.create_user(
            username="cliente-security", password=self.cliente_password,
        )
        self.otro_user = User.objects.create_user(
            username="otro-security", password=self.otro_password,
        )
        self.cliente = self.crear_cliente(self.cliente_user, "SEC-CLIENT-1")
        self.otro_cliente = self.crear_cliente(self.otro_user, "SEC-CLIENT-2")
        self.mesa = Mesa.objects.create(numero=901, capacidad=4)
        self.reserva = Reserva.objects.create(
            cliente=self.cliente, mesa=self.mesa,
            fecha=timezone.localdate() + timedelta(days=3),
            hora=time(18, 0), cantidad_personas=2,
        )
        self.otra_reserva = Reserva.objects.create(
            cliente=self.otro_cliente, mesa=Mesa.objects.create(numero=902, capacidad=4),
            fecha=timezone.localdate() + timedelta(days=3),
            hora=time(19, 0), cantidad_personas=2,
        )
        self.categoria = Categoria.objects.create(nombre="Seguridad")
        self.plato_restaurante = Plato.objects.create(
            categoria=self.categoria, nombre="Plato seguro", precio="9.00", existencias=5,
        )
        self.categoria_cafe = CategoriaCafe.objects.create(nombre="Pruebas de seguridad")
        self.producto = Producto.objects.create(
            nombre="Producto de prueba", precio="5.50", stock=10,
            categoria=self.categoria_cafe,
        )
        self.cliente_cafe = ClienteCafe.objects.create(
            nombre="Cliente de prueba", correo="cliente-sec@example.test",
            usuario=self.cliente_user,
        )
        self.otro_cliente_cafe = ClienteCafe.objects.create(
            nombre="Otro cliente", correo="otro-sec@example.test", usuario=self.otro_user,
        )

    @staticmethod
    def crear_cliente(user, documento):
        persona = Persona.objects.create(
            nombres="Usuario", apellidos="Prueba", documento=documento,
            telefono="900000000", correo=f"{documento.lower()}@example.test",
        )
        return Cliente.objects.create(persona=persona, usuario=user)

    def test_default_requires_token_and_me_returns_profile(self):
        anonimo = APIClient()
        self.assertEqual(anonimo.get("/api/platos/").status_code, status.HTTP_401_UNAUTHORIZED)
        login = anonimo.post(reverse("api-login"), {
            "username": "cliente-security", "password": self.cliente_password,
        }, format="json")
        self.assertEqual(login.status_code, status.HTTP_200_OK)
        self.assertNotEqual(self.cliente_user.password, self.cliente_password)
        self.assertTrue(self.cliente_user.check_password(self.cliente_password))
        anonimo.credentials(HTTP_AUTHORIZATION=f"Token {login.data['token']}")
        perfil = anonimo.get("/api/auth/me/")
        self.assertEqual(perfil.status_code, status.HTTP_200_OK)
        self.assertEqual(perfil.data["username"], "cliente-security")
        incorrecto = APIClient().post(reverse("api-login"), {
            "username": "cliente-security", "password": "incorrecta",
        }, format="json")
        self.assertEqual(incorrecto.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIsNone(authenticate(username="cliente-security", password="incorrecta"))

    def test_cafe_products_public_for_read_admin_only_for_write(self):
        anonimo = APIClient()
        self.assertEqual(anonimo.get("/api/productos/").status_code, status.HTTP_200_OK)
        payload = {
            "nombre": "Producto sin permiso", "precio": "7.00", "stock": 2,
            "activo": True, "categoria": self.categoria_cafe.pk,
        }
        self.client.force_authenticate(user=self.operador)
        self.assertEqual(self.client.post("/api/productos/", payload).status_code,
                         status.HTTP_403_FORBIDDEN)
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.post("/api/productos/", payload).status_code,
                         status.HTTP_201_CREATED)

    def test_operator_can_edit_but_only_staff_can_delete_restaurant_dishes(self):
        self.client.force_authenticate(user=self.operador)
        url = f"/api/platos/{self.plato_restaurante.pk}/"
        self.assertEqual(self.client.patch(url, {"precio": "10.00"}, format="json")
                         .status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_403_FORBIDDEN)
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_204_NO_CONTENT)

    def test_customer_only_sees_their_reservations_and_other_detail_is_404(self):
        self.client.force_authenticate(user=self.cliente_user)
        lista = self.client.get("/api/reservas/")
        self.assertEqual(lista.status_code, status.HTTP_200_OK)
        self.assertEqual([row["reserva_id"] for row in lista.data], [self.reserva.pk])
        respuesta = self.client.get(f"/api/reservas/{self.otra_reserva.pk}/")
        self.assertEqual(respuesta.status_code, status.HTTP_404_NOT_FOUND)

    def test_reservation_validation_and_owner_come_from_server(self):
        self.client.force_authenticate(user=self.cliente_user)
        url = "/api/reservas/"
        payload = {
            "mesa": Mesa.objects.create(numero=903, capacidad=4).pk,
            "fecha": (timezone.localdate() + timedelta(days=4)).isoformat(),
            "hora": "17:00:00", "cantidad_personas": 2,
        }
        invalida = self.client.post(url, {**payload, "cantidad_personas": 0}, format="json")
        self.assertEqual(invalida.status_code, status.HTTP_400_BAD_REQUEST)
        alterada = self.client.post(url, {**payload, "total": "0.01"}, format="json")
        self.assertEqual(alterada.status_code, status.HTTP_400_BAD_REQUEST)
        alterada_cliente = self.client.post(
            url, {**payload, "cliente": self.otro_cliente.pk}, format="json"
        )
        self.assertEqual(alterada_cliente.status_code, status.HTTP_400_BAD_REQUEST)
        creada = self.client.post(url, payload, format="json")
        self.assertEqual(creada.status_code, status.HTTP_201_CREATED, creada.data)
        self.assertEqual(Reserva.objects.get(pk=creada.data["reserva_id"]).cliente_id,
                         self.cliente.pk)

    def test_order_validation_owner_and_server_total(self):
        self.client.force_authenticate(user=self.cliente_user)
        url = "/api/pedidos/crear/"
        item = {"items": [{"producto": self.producto.pk, "cantidad": 2}]}
        self.assertEqual(self.client.post(url, {
            "items": [{"producto": self.producto.pk, "cantidad": 0}],
        }, format="json").status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(self.client.post(url, {
            "items": [{"producto": self.producto.pk, "cantidad": 21}],
        }, format="json").status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(self.client.post(url, {**item, "total": "0.01"}, format="json")
                         .status_code, status.HTTP_400_BAD_REQUEST)
        creado = self.client.post(url, item, format="json")
        self.assertEqual(creado.status_code, status.HTTP_201_CREATED, creado.data)
        self.assertEqual(creado.data["total"], "11.00")
        self.assertEqual(self.producto.__class__.objects.get(pk=self.producto.pk).stock, 8)
        self.assertNotIn("password", str(creado.data).lower())

        intento_cliente_ajeno = self.client.post(url, {
            "cliente": self.otro_cliente_cafe.pk, "items": [
                {"producto": self.producto.pk, "cantidad": 1},
            ],
        }, format="json")
        self.assertEqual(intento_cliente_ajeno.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.otro_user)
        self.assertEqual(self.client.get("/api/pedidos/").data, [])
        self.assertEqual(
            self.client.get(f"/api/pedidos/{creado.data['id']}/").status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(len(self.client.get("/api/pedidos/").data), 1)
