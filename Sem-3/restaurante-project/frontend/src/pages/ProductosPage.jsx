import { useEffect, useState } from 'react'
import api from '../api.js'
import ProductoCard from '../components/ProductoCard.jsx'
import ProductoDetallePage from './ProductoDetallePage.jsx'
import './CatalogoPages.css'

function ProductosPage({ onVolver }) {
  const [productos, setProductos] = useState([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')
  const [productoId, setProductoId] = useState(null)

  useEffect(() => {
    let vigente = true

    async function cargarProductos() {
      setCargando(true)
      setError('')
      try {
        const respuesta = await api.get('productos/')
        if (vigente) setProductos(respuesta.data)
      } catch (fallo) {
        if (vigente) setError(fallo.response?.data?.detail || fallo.message)
      } finally {
        if (vigente) setCargando(false)
      }
    }

    cargarProductos()
    return () => {
      vigente = false
    }
  }, [])

  if (productoId !== null) {
    return (
      <ProductoDetallePage
        productoId={productoId}
        onVolver={() => setProductoId(null)}
      />
    )
  }

  return (
    <main className="catalogo-page">
      <div className="catalogo-nav">
        <button type="button" onClick={onVolver}>Volver al inicio</button>
        <span>Semana 14 · Catálogo de cafetería</span>
      </div>
      <header className="catalogo-hero">
        <p>Catálogo conectado con Django REST</p>
        <h1>Productos de la cafetería</h1>
        <span>Los productos y sus existencias vienen de la base de datos.</span>
      </header>
      {cargando && <p role="status">Cargando productos...</p>}
      {!cargando && error && <p className="catalogo-mensaje error" role="alert">No se pudo cargar: {error}</p>}
      {!cargando && !error && productos.length === 0 && (
        <p className="catalogo-mensaje">No hay productos activos para mostrar.</p>
      )}
      {!cargando && !error && productos.length > 0 && (
        <section className="productos-grid" aria-label="Productos">
          {productos.map((producto) => (
            <ProductoCard
              key={producto.id}
              producto={producto}
              onVerDetalle={setProductoId}
            />
          ))}
        </section>
      )}
    </main>
  )
}

export default ProductosPage
