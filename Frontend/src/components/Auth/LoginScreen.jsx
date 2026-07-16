import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth';
import { useToast } from '../Common/Toast';
import { login as loginRequest } from '../../services/authService';
import { RUTAS_POR_ROL } from '../../utils/constants';
import { Icon } from '../Common/Icon';

/**
 * LoginScreen - Pantalla de inicio de sesión
 *
 * Estados:
 * - loading: mientras se procesa el login
 * - error: mensaje de error si falla
 * - showPassword: toggle visibilidad contraseña
 * - username/password: valores del formulario
 */

export function LoginScreen() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showPassword, setShowPassword] = useState(false);
  const { login } = useAuth();
  const { addToast } = useToast();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    // Validaciones
    if (!username.trim()) {
      setError('Usuario requerido');
      addToast('Ingresa un usuario', 'error');
      return;
    }

    if (!password) {
      setError('Contraseña requerida');
      addToast('Ingresa la contraseña', 'error');
      return;
    }

    setLoading(true);

    try {
      const data = await loginRequest(username, password);

      login(data.usuario, data.token, data.usuario.rol);

      addToast(`¡Bienvenido ${data.usuario.nombre}!`, 'success');
      navigate(RUTAS_POR_ROL[data.usuario.rol] || '/login');
    } catch (err) {
      const msg = err.response?.data?.detail || 'Usuario o contraseña incorrectos';
      setError(msg);
      addToast(msg, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleClearUsername = () => {
    setUsername('');
  };

  return (
    <div className="bg-background text-on-background min-h-screen flex items-center justify-center relative overflow-hidden font-inter">
      {/* Elementos decorativos */}
      <div className="absolute -top-32 -left-32 w-96 h-96 bg-primary-container rounded-full mix-blend-multiply filter blur-3xl opacity-20 pointer-events-none" />
      <div className="absolute -bottom-32 -right-32 w-96 h-96 bg-secondary-container rounded-full mix-blend-multiply filter blur-3xl opacity-20 pointer-events-none" />

      {/* Card de login */}
      <div className="relative z-10 w-full max-w-md px-margin-mobile md:px-0">
        <div className="bg-surface-container-lowest rounded-xl shadow-lg border border-surface-variant overflow-hidden flex flex-col p-8 md:p-10">
          {/* Logo y header */}
          <div className="flex flex-col items-center text-center mb-8">
            <div className="w-24 h-24 mb-6 rounded-full bg-primary flex items-center justify-center shadow-sm text-5xl">
              🥥
            </div>
            <h1 className="font-montserrat text-headline-lg text-primary mb-2">
              Bienvenido a Vamos pa' que coco
            </h1>
            <p className="font-inter text-body-lg text-on-surface-variant">
              Inicia sesión para acceder a tu panel de gestión
            </p>
          </div>

          {/* Formulario */}
          <form onSubmit={handleSubmit} className="flex flex-col gap-6">
            {/* Info sobre roles */}
            <div className="bg-surface-container-low text-on-surface-variant px-4 py-3 rounded-lg flex items-center gap-3 border border-surface-variant">
              <Icon name="badge" filled className="text-primary" />
              <span className="font-inter text-label-md">
                El panel se asignará automáticamente según tus credenciales.
              </span>
            </div>

            {/* Campo usuario */}
            <div className="flex flex-col gap-2">
              <label htmlFor="username" className="font-inter text-label-md text-on-surface">
                Usuario o Correo Electrónico
              </label>
              <div className="relative">
                <Icon
                  name="person"
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant"
                />
                <input
                  id="username"
                  type="text"
                  className="w-full h-touch-target pl-10 pr-10 bg-surface-container-lowest border border-outline-variant rounded-lg focus:ring-2 focus:ring-primary focus:border-primary text-body-md text-on-surface transition-colors"
                  placeholder="Ej: admin o chef@vamospaque.com"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  disabled={loading}
                  autoComplete="username"
                />
                {username && (
                  <button
                    type="button"
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-on-surface-variant hover:text-on-surface focus:outline-none"
                    onClick={handleClearUsername}
                    aria-label="Limpiar campo"
                    disabled={loading}
                  >
                    <Icon name="close" className="text-lg" />
                  </button>
                )}
              </div>
            </div>

            {/* Campo contraseña */}
            <div className="flex flex-col gap-2">
              <label htmlFor="password" className="font-inter text-label-md text-on-surface">
                Contraseña
              </label>
              <div className="relative">
                <Icon
                  name="lock"
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant"
                />
                <input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  className="w-full h-touch-target pl-10 pr-10 bg-surface-container-lowest border border-outline-variant rounded-lg focus:ring-2 focus:ring-primary focus:border-primary text-body-md text-on-surface transition-colors"
                  placeholder="••••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  disabled={loading}
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-on-surface-variant hover:text-on-surface focus:outline-none"
                  onClick={() => setShowPassword(!showPassword)}
                  aria-label={showPassword ? 'Ocultar contraseña' : 'Mostrar contraseña'}
                  disabled={loading}
                >
                  <Icon name={showPassword ? 'visibility' : 'visibility_off'} className="text-lg" />
                </button>
              </div>
            </div>

            {/* Mensaje de error */}
            {error && (
              <div className="bg-error-container text-on-error-container px-4 py-3 rounded-lg flex items-center gap-3">
                <Icon name="error" className="text-error" />
                <span className="font-inter text-label-md">{error}</span>
              </div>
            )}

            {/* Botón submit */}
            <button
              type="submit"
              disabled={loading}
              className="w-full h-touch-target bg-primary hover:bg-surface-tint text-on-primary font-inter text-label-xl rounded-lg shadow-md hover:shadow-lg transition-all active:scale-95 flex items-center justify-center mt-2 disabled:opacity-70 disabled:cursor-not-allowed"
            >
              {loading ? 'INICIANDO SESIÓN...' : 'INICIAR SESIÓN'}
            </button>
          </form>

          {/* Footer */}
          <div className="mt-8 flex flex-col items-center gap-4 border-t border-outline-variant pt-6">
            <button
              type="button"
              className="font-inter text-label-md text-primary hover:text-primary-container transition-colors bg-transparent border-none cursor-pointer"
            >
              ¿Olvidaste tu contraseña?
            </button>
            <button
              type="button"
              className="font-inter text-label-md text-on-surface-variant hover:text-on-surface transition-colors flex items-center gap-2 bg-transparent border-none cursor-pointer"
            >
              <Icon name="support_agent" className="text-sm" />
              Contactar soporte
            </button>
          </div>

          {/* Credenciales de prueba */}
          <div className="mt-6 bg-secondary-container/20 border border-secondary-container rounded-lg p-4 text-center">
            <p className="font-inter text-label-md text-on-surface mb-2">Credenciales de prueba:</p>
            <ul className="font-inter text-body-md text-on-surface-variant space-y-1">
              <li>
                <strong>mesero1</strong> / 1234
              </li>
              <li>
                <strong>cocinero1</strong> / 1234
              </li>
              <li>
                <strong>admin</strong> / 1234
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}

export default LoginScreen;
