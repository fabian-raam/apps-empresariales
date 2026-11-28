"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from catalogo.api_views import CategoriaCafeViewSet, ProductoViewSet
from pedidos.api_views import PedidoViewSet, crear_pedido
from core.api_views import usuario_actual
from restaurante.api_views import (
    CategoriaViewSet as CategoriaRestauranteViewSet,
    MesaViewSet,
    PlatoViewSet,
    ReservaReadOnlyViewSet,
)

router = DefaultRouter()
router.register("productos", ProductoViewSet, basename="api-producto")
router.register("cafeteria/categorias", CategoriaCafeViewSet, basename="api-categoria-cafe")
router.register("pedidos", PedidoViewSet, basename="api-pedido")
router.register("platos", PlatoViewSet, basename="api-plato")
router.register("categorias", CategoriaRestauranteViewSet, basename="api-categoria")
router.register("mesas", MesaViewSet, basename="api-mesa")
router.register("reservas", ReservaReadOnlyViewSet, basename="api-reserva")

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/login/', obtain_auth_token, name='api-login'),
    path('api/auth/me/', usuario_actual, name='api-usuario-actual'),
    path('api/pedidos/crear/', crear_pedido, name='api-pedido-crear'),
    path('api/', include(router.urls)),
    path("", include("restaurante.urls")),
]
