import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  listarUsuarios,
  crearUsuario,
  cambiarEstadoUsuario,
} from '../../services/usuarioService';
import { Modal } from '../Common/Modal';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatRol } from '../../utils/formatters';
import { ROLES } from '../../utils/constants';

const FORM_INICIAL = {
  nombre: '',
  username: '',
  password: '',
  rol: ROLES.MESERO,
  dni: '',
  telefono: '',
};

export function UsuariosView() {
  const [usuarios, setUsuarios] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filtroRol, setFiltroRol] = useState('');
  const [filtroEstado, setFiltroEstado] = useState('');
  const [busqueda, setBusqueda] = useState('');
  const [modalAbierto, setModalAbierto] = useState(false);
  const [form, setForm] = useState(FORM_INICIAL);
  const [guardando, setGuardando] = useState(false);
  const { addToast } = useToast();
  const navigate = useNavigate();

  const cargar = async () => {
    setLoading(true);
    try {
      const data = await listarUsuarios();
      setUsuarios(data);
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al cargar usuarios', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargar();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const usuariosFiltrados = useMemo(() => {
    return usuarios.filter((u) => {
      if (filtroRol && u.rol !== filtroRol) return false;
      if (filtroEstado === 'activo' && !u.activo) return false;
      if (filtroEstado === 'inactivo' && u.activo) return false;
      if (busqueda.trim() && !u.nombre.toLowerCase().includes(busqueda.trim().toLowerCase())) {
        return false;
      }
      return true;
    });
  }, [usuarios, filtroRol, filtroEstado, busqueda]);

  const handleCrear = async (e) => {
    e.preventDefault();
    setGuardando(true);
    try {
      await crearUsuario(form);
      addToast('Usuario creado', 'success');
      setModalAbierto(false);
      setForm(FORM_INICIAL);
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al crear usuario', 'error');
    } finally {
      setGuardando(false);
    }
  };

  const handleToggleEstado = async (usuario) => {
    try {
      await cambiarEstadoUsuario(usuario.id, !usuario.activo);
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al actualizar usuario', 'error');
    }
  };

  if (loading) return <Loading texto="Cargando personal..." />;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
        <h1 className="font-montserrat text-display-lg text-on-surface">Personal</h1>
        <button
          onClick={() => setModalAbierto(true)}
          className="h-touch-target px-5 bg-primary text-on-primary font-inter text-label-xl rounded-lg flex items-center gap-2 shadow-sm active:scale-95"
        >
          <Icon name="person_add" /> Crear Empleado
        </button>
      </div>

      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Icon name="search" className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant" />
          <input
            type="text"
            placeholder="Buscar por nombre..."
            value={busqueda}
            onChange={(e) => setBusqueda(e.target.value)}
            className="w-full pl-10 pr-4 h-touch-target rounded-lg border border-outline-variant bg-surface-container-lowest font-inter text-body-md"
          />
        </div>
        <select
          value={filtroRol}
          onChange={(e) => setFiltroRol(e.target.value)}
          className="h-touch-target px-4 rounded-lg border border-outline-variant bg-surface-container-lowest font-inter text-body-md"
        >
          <option value="">Todos los roles</option>
          <option value="mesero">Mesero</option>
          <option value="cocinero">Cocinero</option>
          <option value="admin">Administrador</option>
          <option value="cajero">Cajero</option>
        </select>
        <select
          value={filtroEstado}
          onChange={(e) => setFiltroEstado(e.target.value)}
          className="h-touch-target px-4 rounded-lg border border-outline-variant bg-surface-container-lowest font-inter text-body-md"
        >
          <option value="">Todos los estados</option>
          <option value="activo">Activo</option>
          <option value="inactivo">Inactivo</option>
        </select>
      </div>

      <div className="bg-surface-container-lowest border border-outline-variant rounded-xl overflow-x-auto shadow-sm">
        <table className="w-full min-w-[700px] border-collapse">
          <thead>
            <tr className="text-left bg-surface-container-low">
              <th className="p-4 font-inter text-label-md text-on-surface-variant">Nombre</th>
              <th className="p-4 font-inter text-label-md text-on-surface-variant">Usuario</th>
              <th className="p-4 font-inter text-label-md text-on-surface-variant">Rol</th>
              <th className="p-4 font-inter text-label-md text-on-surface-variant">Estado</th>
              <th className="p-4" />
            </tr>
          </thead>
          <tbody>
            {usuariosFiltrados.map((u) => (
              <tr key={u.id} className="border-t border-outline-variant">
                <td className="p-4 font-inter text-body-md">{u.nombre}</td>
                <td className="p-4 font-inter text-body-md text-on-surface-variant">{u.username}</td>
                <td className="p-4 font-inter text-body-md">{formatRol(u.rol)}</td>
                <td className="p-4">
                  <span
                    className={`inline-flex items-center px-2.5 py-0.5 rounded-full font-inter text-label-md ${
                      u.activo
                        ? 'bg-[#34A853]/15 text-[#1e7e34]'
                        : 'bg-error-container text-on-error-container'
                    }`}
                  >
                    {u.activo ? 'Activo' : 'Inactivo'}
                  </span>
                </td>
                <td className="p-4">
                  <div className="flex gap-2">
                    <button
                      onClick={() => navigate(`/dashboard/usuarios/${u.id}`)}
                      className="px-3 py-1.5 rounded-lg border border-outline-variant font-inter text-label-md hover:bg-surface-container-high"
                    >
                      Ver Ficha
                    </button>
                    <button
                      onClick={() => handleToggleEstado(u)}
                      className="px-3 py-1.5 rounded-lg border border-outline-variant font-inter text-label-md hover:bg-surface-container-high"
                    >
                      {u.activo ? 'Desactivar' : 'Activar'}
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <Modal isOpen={modalAbierto} onClose={() => setModalAbierto(false)} title="Crear empleado">
        <form onSubmit={handleCrear} className="flex flex-col gap-3">
          <input
            type="text"
            placeholder="Nombre completo"
            value={form.nombre}
            onChange={(e) => setForm({ ...form, nombre: e.target.value })}
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
          />
          <input
            type="text"
            placeholder="Usuario (login)"
            value={form.username}
            onChange={(e) => setForm({ ...form, username: e.target.value })}
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
          />
          <input
            type="password"
            placeholder="Contraseña"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
          />
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <input
              type="text"
              placeholder="DNI (opcional)"
              value={form.dni}
              onChange={(e) => setForm({ ...form, dni: e.target.value })}
              className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
            />
            <input
              type="text"
              placeholder="Teléfono (opcional)"
              value={form.telefono}
              onChange={(e) => setForm({ ...form, telefono: e.target.value })}
              className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
            />
          </div>
          <select
            value={form.rol}
            onChange={(e) => setForm({ ...form, rol: e.target.value })}
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
          >
            <option value={ROLES.MESERO}>Mesero</option>
            <option value={ROLES.COCINERO}>Cocinero</option>
            <option value={ROLES.ADMIN}>Administrador</option>
          </select>
          <button
            type="submit"
            disabled={guardando}
            className="h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg disabled:opacity-50"
          >
            {guardando ? 'Creando...' : 'Crear empleado'}
          </button>
        </form>
      </Modal>
    </div>
  );
}

export default UsuariosView;
