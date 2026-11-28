import { useEffect, useState } from 'react'
import api from '../api.js'
import PedidoDetallePage from './PedidoDetallePage.jsx'
import './PedidosPage.css'

function PedidosPage({ onVolver }) {
  const [pedidos, setPedidos] = useState([])
  const [buscar, setBuscar] = useState('')
  const [pedidoId, setPedidoId] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let vigente = true

    async function cargarPedidos() {
      setCargando(true)
      setError('')
      try {
        const respuesta = await api.get('pedidos/', {
          params: buscar.trim() ? { search: buscar.trim() } : {},
        })
        if (vigente) setPedidos(respuesta.data)
      } catch (fallo) {
        if (vigente) setError(fallo.response?.data?.detail || fallo.message)
      } finally {
        if (vigente) setCargando(false)
      }
    }

    cargarPedidos()
    return () => {
      vigente = false
    }
  }, [buscar])

  if (pedidoId !== null) {
    return <PedidoDetallePage pedidoId={pedidoId} onVolver={() => setPedidoId(null)} />
  }

  return (
    <main className="pedidos-page">
      <div className="pedidos-nav">
        <button className="pedidos-volver" type="button" onClick={onVolver}>Volver al inicio</button>
        <span>Semana 14 · Pedidos</span>
      </div>
      <header className="pedidos-hero">
        <p>Proyecto integrador · Restaurante</p>
        <h1>Pedidos registrados</h1>
        <span>Lista y detalle consultados desde la API de Django.</span>
      </header>
      <label className="pedidos-buscar">
        Buscar por cliente, estado o producto
        <input value={buscar} onChange={(evento) => setBuscar(evento.target.value)} placeholder="Escribe para buscar" />
      </label>
      {cargando && <p role="status">Cargando pedidos...</p>}
      {!cargando && error && <p className="pedidos-error" role="alert">No se pudo cargar: {error}</p>}
      {!cargando && !error && pedidos.length === 0 && <p className="pedidos-vacio">No hay pedidos registrados.</p>}
      {!cargando && !error && pedidos.length > 0 && (
        <section className="pedidos-lista" aria-label="Pedidos">
          {pedidos.map((pedido) => (
            <article className="pedido-fila" key={pedido.id}>
              <div>
                <p>Pedido #{pedido.id} · {pedido.estado}</p>
                <h2>{pedido.cliente.nombre}</h2>
                <span>{pedido.detalles.length} líneas · S/ {Number(pedido.total).toFixed(2)}</span>
              </div>
              <button type="button" onClick={() => setPedidoId(pedido.id)}>Ver detalle</button>
            </article>
          ))}
        </section>
      )}
    </main>
  )
}

export default PedidosPage
