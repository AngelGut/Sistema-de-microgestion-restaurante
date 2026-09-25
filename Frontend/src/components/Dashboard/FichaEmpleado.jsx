import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { obtenerUsuario, actualizarUsuario, cambiarEstadoUsuario } from '../../services/usuarioService';
import { Loading } from '../Common/Loading';
import { useToast } from '../Common/Toast';
import { ROLES } from '../../utils/constants';

const CAMPOS_INICIALES = {
  nombre: '',
  dni: '',
  telefono: '',
  direccion: '',
  rol: ROLES.MESERO,
};

export function FichaEmpleado() {
  const { usuarioId } = useParams();
  const { addToast } = useToast();

  const [usuario, setUsuario] = useState(null);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState(CAMPOS_INICIALES);
  const [guardando, setGuardando] = useState(false);

  const cargar = async () => {
    setLoading(true);
    try {
      const data = await obtenerUsuario(usuarioId);
      setUsuario(data);
      setForm({
        nombre: data.nombre,
        dni: data.dni || '',
        telefono: data.telefono || '',
        direccion: data.direccion || '',
        rol: data.rol,
      });
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al cargar el empleado', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargar();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [usuarioId]);

  const handleGuardar = async (e) => {
    e.preventDefault();
    setGuardando(true);
    try {
      await actualizarUsuario(usuarioId, form);
      addToast('Empleado actualizado', 'success');
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al guardar', 'error');
    } finally {
      setGuardando(false);
    }
  };

  const handleToggleEstado = async () => {
    try {
      await cambiarEstadoUsuario(usuarioId, !usuario.activo);
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al actualizar estado', 'error');
    }
  };

  if (loading) return <Loading texto="Cargando ficha..." />;
  if (!usuario) return null;

  return (
    <div className="flex flex-col gap-6 max-w-2xl">
      <h1 className="font-montserrat text-display-lg text-on-surface">Ficha de empleado</h1>

      <div className="bg-surface-container-lowest border border-outline-variant rounded-xl p-6 shadow-sm flex flex-col gap-6">
        <div className="flex flex-wrap items-center gap-4">
          <div className="w-20 h-20 rounded-full bg-primary text-on-primary flex items-center justify-center font-montserrat text-headline-lg shrink-0">
            {usuario.nombre?.[0]?.toUpperCase()}
          </div>
          <div className="min-w-0">
            <div className="font-inter text-label-xl text-on-surface">{usuario.username}</div>
            <span
              className={`inline-flex items-center px-2.5 py-0.5 rounded-full font-inter text-label-md mt-1 ${
                usuario.activo
                  ? 'bg-[#34A853]/15 text-[#1e7e34]'
                  : 'bg-error-container text-on-error-container'
              }`}
            >
              {usuario.activo ? 'Activo' : 'Inactivo'}
            </span>
          </div>
          <button
            onClick={handleToggleEstado}
            className="sm:ml-auto h-touch-target px-4 rounded-lg border border-outline-variant font-inter text-label-md"
          >
            {usuario.activo ? 'Desactivar' : 'Activar'}
          </button>
        </div>

        <form onSubmit={handleGuardar} className="flex flex-col gap-4">
          <div>
            <label className="font-inter text-label-md text-on-surface-variant block mb-1">
              Nombre completo
            </label>
            <input
              type="text"
              value={form.nombre}
              onChange={(e) => setForm({ ...form, nombre: e.target.value })}
              className="w-full h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="font-inter text-label-md text-on-surface-variant block mb-1">
                DNI / Cédula
              </label>
              <input
                type="text"
                value={form.dni}
                onChange={(e) => setForm({ ...form, dni: e.target.value })}
                className="w-full h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
              />
            </div>
            <div>
              <label className="font-inter text-label-md text-on-surface-variant block mb-1">
                Teléfono
              </label>
              <input
                type="text"
                value={form.telefono}
                onChange={(e) => setForm({ ...form, telefono: e.target.value })}
                className="w-full h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
              />
            </div>
          </div>

          <div>
            <label className="font-inter text-label-md text-on-surface-variant block mb-1">
              Dirección
            </label>
            <textarea
              value={form.direccion}
              onChange={(e) => setForm({ ...form, direccion: e.target.value })}
              rows={2}
              className="w-full p-4 border border-outline-variant rounded-lg font-inter text-body-md resize-none"
            />
          </div>

          <div>
            <label className="font-inter text-label-md text-on-surface-variant block mb-1">
              Rol
            </label>
            <select
              value={form.rol}
              onChange={(e) => setForm({ ...form, rol: e.target.value })}
              className="w-full h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
            >
              <option value={ROLES.MESERO}>Mesero</option>
              <option value={ROLES.COCINERO}>Cocinero</option>
              <option value={ROLES.ADMIN}>Administrador</option>
              <option value="cajero">Cajero</option>
            </select>
          </div>

          <button
            type="submit"
            disabled={guardando}
            className="h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg disabled:opacity-50"
          >
            {guardando ? 'Guardando...' : 'Guardar cambios'}
          </button>
        </form>
      </div>
    </div>
  );
}

export default FichaEmpleado;
