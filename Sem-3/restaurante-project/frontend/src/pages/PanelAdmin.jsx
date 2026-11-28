import { useCallback, useEffect, useState } from 'react'
import api from '../api.js'
import './PanelAdmin.css'

const formularioVacio = { categoria: '', nombre: '', precio: '', existencias: '', img_url: '' }

function mensajeError(error) {
  const detalle = error.response?.data
  if (typeof detalle === 'string') return detalle
  if (detalle && typeof detalle === 'object') return JSON.stringify(detalle)
  return error.message
}

function PanelAdmin({ usuario, onVolver }) {
  const [datos, setDatos] = useState({ platos: [], categorias: [], mesas: [], reservas: [] })
  const [pestana, setPestana] = useState('platos')
  const [formulario, setFormulario] = useState(formularioVacio)
  const [platoEditando, setPlatoEditando] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')
  const [aviso, setAviso] = useState('')

  const cargar = useCallback(async () => {
    setCargando(true)
    setError('')
    try {
      const [platos, categorias, mesas, reservas] = await Promise.all([
        api.get('platos/'), api.get('categorias/'), api.get('mesas/'), api.get('reservas/'),
      ])
      setDatos({ platos: platos.data, categorias: categorias.data, mesas: mesas.data, reservas: reservas.data })
    } catch (fallo) {
      setError(mensajeError(fallo))
    } finally {
      setCargando(false)
    }
  }, [])

  useEffect(() => { Promise.resolve().then(cargar) }, [cargar])

  function editar(plato) {
    setPlatoEditando(plato.plato_id)
    setFormulario({
      categoria: String(plato.categoria), nombre: plato.nombre,
      precio: plato.precio, existencias: String(plato.existencias), img_url: plato.img_url || '',
    })
    setPestana('platos')
    setAviso('')
  }

  function cancelarEdicion() {
    setPlatoEditando(null)
    setFormulario(formularioVacio)
  }

  async function guardar(evento) {
    evento.preventDefault()
    setError('')
    setAviso('')
    const payload = {
      ...formulario,
      categoria: Number(formulario.categoria),
      precio: formulario.precio,
      existencias: Number(formulario.existencias),
    }
    try {
      if (platoEditando) await api.patch(`platos/${platoEditando}/`, payload)
      else await api.post('platos/', payload)
      setAviso(platoEditando ? 'Plato actualizado.' : 'Plato creado.')
      cancelarEdicion()
      await cargar()
    } catch (fallo) {
      setError(mensajeError(fallo))
    }
  }

  async function eliminar(plato) {
    if (!window.confirm(`¿Eliminar ${plato.nombre}?`)) return
    setError('')
    setAviso('')
    try {
      await api.delete(`platos/${plato.plato_id}/`)
      setAviso('Plato eliminado.')
      await cargar()
    } catch (fallo) {
      setError(mensajeError(fallo))
    }
  }

  return (
    <main className="panel-admin">
      <header className="panel-admin-header">
        <button type="button" onClick={onVolver}>Volver</button>
        <div><p>Restaurante La Mesa · React</p><h1>Panel administrativo</h1></div>
        <span>{usuario.is_staff ? 'Administrador' : 'Operador'}</span>
      </header>
      <nav className="panel-admin-tabs" aria-label="Administración">
        {['platos', 'reservas', 'mesas'].map((nombre) => (
          <button key={nombre} className={pestana === nombre ? 'activo' : ''} type="button" onClick={() => setPestana(nombre)}>
            {nombre[0].toUpperCase() + nombre.slice(1)}
          </button>
        ))}
      </nav>
      {error && <p className="panel-admin-error" role="alert">{error}</p>}
      {aviso && <p className="panel-admin-aviso" role="status">{aviso}</p>}
      {cargando && <p role="status">Cargando información del servidor…</p>}

      {!cargando && pestana === 'platos' && (
        <section className="panel-admin-contenido">
          <form className="panel-admin-form" onSubmit={guardar}>
            <h2>{platoEditando ? 'Editar plato' : 'Crear plato'}</h2>
            <label>Categoría<select required value={formulario.categoria} onChange={(e) => setFormulario({ ...formulario, categoria: e.target.value })}>
              <option value="">Seleccionar</option>
              {datos.categorias.map((categoria) => <option key={categoria.categoria_id} value={categoria.categoria_id}>{categoria.nombre}</option>)}
            </select></label>
            <label>Nombre<input required maxLength="100" value={formulario.nombre} onChange={(e) => setFormulario({ ...formulario, nombre: e.target.value })} /></label>
            <label>Precio<input required type="number" min="0.01" step="0.01" value={formulario.precio} onChange={(e) => setFormulario({ ...formulario, precio: e.target.value })} /></label>
            <label>Existencias<input required type="number" min="0" step="1" value={formulario.existencias} onChange={(e) => setFormulario({ ...formulario, existencias: e.target.value })} /></label>
            <label>Imagen URL<input type="url" value={formulario.img_url} onChange={(e) => setFormulario({ ...formulario, img_url: e.target.value })} /></label>
            <div className="panel-admin-acciones">
              <button type="submit">{platoEditando ? 'Guardar cambios' : 'Crear plato'}</button>
              {platoEditando && <button type="button" onClick={cancelarEdicion}>Cancelar</button>}
            </div>
          </form>
          <div className="panel-admin-tabla">
            <h2>Platos</h2>
            {datos.platos.map((plato) => (
              <article key={plato.plato_id}>
                <div><strong>{plato.nombre}</strong><span>{plato.categoria} · S/ {plato.precio} · Stock {plato.existencias}</span></div>
                <button type="button" onClick={() => editar(plato)}>Editar</button>
                {usuario.is_staff && <button className="peligro" type="button" onClick={() => eliminar(plato)}>Eliminar</button>}
              </article>
            ))}
            {datos.platos.length === 0 && <p>No hay platos registrados.</p>}
          </div>
        </section>
      )}

      {!cargando && pestana === 'reservas' && (
        <section className="panel-admin-lista"><h2>Reservas accesibles a tu perfil</h2>
          {datos.reservas.map((reserva) => (
            <article key={reserva.reserva_id}><strong>Reserva #{reserva.reserva_id} · {reserva.estado}</strong>
              <span>{reserva.cliente.persona.nombres} {reserva.cliente.persona.apellidos} · Mesa {reserva.mesa} · {reserva.fecha} {reserva.hora} · {reserva.cantidad_personas} personas</span></article>
          ))}
          {datos.reservas.length === 0 && <p>No hay reservas para mostrar.</p>}
        </section>
      )}

      {!cargando && pestana === 'mesas' && (
        <section className="panel-admin-lista"><h2>Mesas</h2>
          {datos.mesas.map((mesa) => <article key={mesa.mesa_id}><strong>Mesa {mesa.numero}</strong><span>Capacidad: {mesa.capacidad} · {mesa.disponible ? 'Disponible' : 'No disponible'}</span></article>)}
          {datos.mesas.length === 0 && <p>No hay mesas registradas.</p>}
        </section>
      )}
    </main>
  )
}

export default PanelAdmin
