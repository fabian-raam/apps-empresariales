import { useEffect, useState } from 'react'
import api from '../api.js'
import './CatalogoPages.css'

function ProductoDetallePage({ productoId, onVolver }) {
  const [producto, setProducto] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let vigente = true

    async function cargarDetalle() {
      setCargando(true)
      setError('')
      try {
        const respuesta = await api.get(`productos/${productoId}/`)
        if (vigente) setProducto(respuesta.data)
      } catch (fallo) {
        if (vigente) setError(fallo.response?.data?.detail || fallo.message)
      } finally {
        if (vigente) setCargando(false)
      }
    }

    cargarDetalle()
    return () => {
      vigente = false
    }
  }, [productoId])

  return (
    <main className="catalogo-page">
      <div className="catalogo-nav">
        <button type="button" onClick={onVolver}>Volver al catálogo</button>
        <span>Detalle · /productos/{productoId}</span>
      </div>
      {cargando && <p role="status">Cargando detalle...</p>}
      {!cargando && error && <p className="catalogo-mensaje error" role="alert">No se pudo cargar: {error}</p>}
      {!cargando && !error && producto && (
        <article className="producto-detalle">
          <p>{producto.categoria_nombre}</p>
          <h1>{producto.nombre}</h1>
          <p className="producto-card-precio">S/ {Number(producto.precio).toFixed(2)}</p>
          <p>Stock: {producto.stock}</p>
          <p>Identificador: {producto.id}</p>
        </article>
      )}
    </main>
  )
}

export default ProductoDetallePage
