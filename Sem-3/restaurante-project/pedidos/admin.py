from django.contrib import admin

from .models import Cliente, DetallePedido, Pago, Pedido


admin.site.register(Cliente)
admin.site.register(Pedido)
admin.site.register(DetallePedido)
admin.site.register(Pago)
