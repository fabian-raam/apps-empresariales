import { useState } from 'react'
import api, { TOKEN_KEY } from '../api.js'
import './Login.css'

function Login({ onLogin }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)

  async function iniciarSesion(evento) {
    evento.preventDefault()
    setError('')
    setEnviando(true)
    try {
      const respuesta = await api.post('login/', { username, password })
      sessionStorage.setItem(TOKEN_KEY, respuesta.data.token)
      const perfil = await api.get('auth/me/')
      onLogin(perfil.data)
    } catch (fallo) {
      sessionStorage.removeItem(TOKEN_KEY)
      setError(fallo.response?.data?.non_field_errors?.[0] || 'Usuario o contraseña incorrectos.')
    } finally {
      setEnviando(false)
    }
  }

  return (
    <main className="login-contenedor">
      <form className="login-tarjeta" onSubmit={iniciarSesion}>
        <p className="login-etiqueta">Restaurante La Mesa</p>
        <h1>Iniciar sesión</h1>
        <label>Usuario
          <input autoComplete="username" value={username} onChange={(e) => setUsername(e.target.value)} required />
        </label>
        <label>Contraseña
          <input type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        </label>
        {error && <p className="login-error" role="alert">{error}</p>}
        <button type="submit" disabled={enviando}>{enviando ? 'Ingresando…' : 'Ingresar'}</button>
      </form>
    </main>
  )
}

export default Login
