import { useEffect, useState } from 'react'
import api from '../api.js'
import './PedidosPage.css'

function PedidoDetallePage({ pedidoId, onVolver }) {
  const [pedido, setPedido] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let vigente = true

    async function cargarPedido() {
      setCargando(true)
      setError('')
      try {
        const respuesta = await api.get(`pedidos/${pedidoId}/`)
        if (vigente) setPedido(respuesta.data)
      } catch (fallo) {
        if (vigente) setError(fallo.response?.data?.detail || fallo.message)
      } finally {
        if (vigente) setCargando(false)
      }
    }

    cargarPedido()
    return () => {
      vigente = false
    }
  }, [pedidoId])

  return (
    <main className="pedidos-page">
      <button className="pedidos-volver" type="button" onClick={onVolver}>Volver a pedidos</button>
      <p className="pedidos-ruta">Detalle · /pedidos/{pedidoId}</p>
      {cargando && <p role="status">Cargando pedido...</p>}
      {!cargando && error && <p className="pedidos-error" role="alert">No se pudo cargar: {error}</p>}
      {!cargando && !error && pedido && (
        <article className="pedido-detalle">
          <p>Pedido #{pedido.id} · {pedido.estado}</p>
          <h1>{pedido.cliente.nombre}</h1>
          <p>{pedido.cliente.correo}</p>
          <ul>
            {pedido.detalles.map((detalle) => (
              <li key={detalle.id}>
                <span>{detalle.cantidad} × {detalle.producto.nombre}</span>
                <span>S/ {(Number(detalle.precio_unitario) * detalle.cantidad).toFixed(2)}</span>
              </li>
            ))}
          </ul>
          <p className="pedido-total">Total: S/ {Number(pedido.total).toFixed(2)}</p>
          <p>Pago: {pedido.pago?.estado || 'Sin pago registrado'}</p>
          <p>Referencia simulada: {pedido.pago?.referencia || '—'}</p>
        </article>
      )}
    </main>
  )
}

export default PedidoDetallePage
