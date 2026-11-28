function ProductoCard({ producto, onVerDetalle }) {
  return (
    <article className="producto-card">
      <div>
        <p className="producto-card-categoria">{producto.categoria_nombre}</p>
        <h2>{producto.nombre}</h2>
      </div>
      <p className="producto-card-precio">S/ {Number(producto.precio).toFixed(2)}</p>
      <p className={producto.stock > 0 ? 'producto-stock disponible' : 'producto-stock agotado'}>
        {producto.stock > 0 ? `${producto.stock} disponibles` : 'Agotado'}
      </p>
      <button type="button" onClick={() => onVerDetalle(producto.id)}>
        Ver detalle
      </button>
    </article>
  )
}

export default ProductoCard
