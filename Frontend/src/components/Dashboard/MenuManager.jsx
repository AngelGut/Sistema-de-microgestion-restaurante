import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  listarTodosProductos,
  listarCategorias,
  desactivarProducto,
  activarProducto,
} from '../../services/productoService';
import { urlArchivo } from '../../services/api';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatPrecio } from '../../utils/formatters';

const ESTADOS_CICLO = ['todos', 'activos', 'inactivos'];
const ESTADO_INFO = {
  todos: { label: 'Todos', icon: 'list' },
  activos: { label: 'Activos', icon: 'check_circle' },
  inactivos: { label: 'Inactivos', icon: 'cancel' },
};

export function MenuManager() {
  const [productos, setProductos] = useState([]);
  const [categorias, setCategorias] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busqueda, setBusqueda] = useState('');
  const [categoriaFiltro, setCategoriaFiltro] = useState('todas');
  const [estadoFiltro, setEstadoFiltro] = useState('todos');
  const { addToast } = useToast();
  const navigate = useNavigate();

  const cargar = async () => {
    setLoading(true);
    try {
      const [prods, cats] = await Promise.all([listarTodosProductos(), listarCategorias()]);
      setProductos(prods);
      setCategorias(cats);
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al cargar el menú', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargar();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleDesactivar = async (productoId) => {
    try {
      await desactivarProducto(productoId);
      addToast('Producto desactivado', 'success');
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al desactivar producto', 'error');
    }
  };

  const handleActivar = async (productoId) => {
    try {
      await activarProducto(productoId);
      addToast('Producto activado', 'success');
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al activar producto', 'error');
    }
  };

  const handleCiclarEstado = () => {
    const siguiente = ESTADOS_CICLO[(ESTADOS_CICLO.indexOf(estadoFiltro) + 1) % ESTADOS_CICLO.length];
    setEstadoFiltro(siguiente);
  };

  const productosFiltrados = useMemo(() => {
    const q = busqueda.trim().toLowerCase();
    return productos.filter((p) => {
      if (estadoFiltro === 'activos' && !p.activo) return false;
      if (estadoFiltro === 'inactivos' && p.activo) return false;
      if (categoriaFiltro !== 'todas' && String(p.categoria_id) !== categoriaFiltro) return false;
      if (q && !p.nombre.toLowerCase().includes(q)) return false;
      return true;
    });
  }, [productos, busqueda, categoriaFiltro, estadoFiltro]);

  if (loading) return <Loading texto="Cargando menú..." />;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
        <h1 className="font-montserrat text-display-lg text-on-surface">Menú</h1>
        <button
          onClick={() => navigate('/dashboard/menu/nuevo')}
          className="h-touch-target px-5 bg-primary text-on-primary rounded-lg font-inter text-label-xl flex items-center gap-2 shadow-sm active:scale-95"
        >
          <Icon name="add" /> Crear Producto
        </button>
      </div>

      {/* Barra de búsqueda y filtros */}
      <div className="flex flex-col md:flex-row gap-3">
        <div className="relative flex-1">
          <Icon
            name="search"
            className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant"
          />
          <input
            type="text"
            value={busqueda}
            onChange={(e) => setBusqueda(e.target.value)}
            placeholder="Buscar producto por nombre..."
            className="w-full h-touch-target pl-10 pr-4 border border-outline-variant rounded-lg font-inter text-body-md bg-surface-container-lowest"
          />
        </div>

        <div className="relative">
          <select
            value={categoriaFiltro}
            onChange={(e) => setCategoriaFiltro(e.target.value)}
            className="h-touch-target w-full md:w-56 pl-4 pr-10 appearance-none border border-outline-variant rounded-lg font-inter text-body-md bg-surface-container-lowest"
          >
            <option value="todas">Todas las categorías</option>
            {categorias.map((c) => (
              <option key={c.id} value={String(c.id)}>
                {c.nombre}
              </option>
            ))}
          </select>
          <Icon
            name="expand_more"
            className="absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none text-on-surface-variant"
          />
        </div>

        <button
          onClick={handleCiclarEstado}
          className="h-touch-target px-5 border border-outline-variant rounded-lg font-inter text-body-md flex items-center justify-center gap-2 bg-surface-container-lowest hover:bg-surface-container-high whitespace-nowrap"
        >
          <Icon name={ESTADO_INFO[estadoFiltro].icon} className="text-[20px]" />
          {ESTADO_INFO[estadoFiltro].label}
        </button>
      </div>

      <div className="bg-surface-container-lowest border border-outline-variant rounded-xl overflow-x-auto shadow-sm">
        <table className="w-full min-w-[700px] border-collapse">
          <thead>
            <tr className="text-left bg-surface-container-low">
              <th className="p-4 font-inter text-label-md text-on-surface-variant">Producto</th>
              <th className="p-4 font-inter text-label-md text-on-surface-variant">Categoría</th>
              <th className="p-4 font-inter text-label-md text-on-surface-variant">Precio</th>
              <th className="p-4 font-inter text-label-md text-on-surface-variant">Estado</th>
              <th className="p-4" />
            </tr>
          </thead>
          <tbody>
            {productosFiltrados.length === 0 ? (
              <tr>
                <td colSpan={5} className="p-8 text-center font-inter text-body-md text-on-surface-variant">
                  No hay productos que coincidan con la búsqueda/filtros.
                </td>
              </tr>
            ) : (
              productosFiltrados.map((p) => (
                <tr key={p.id} className="border-t border-outline-variant">
                  <td className="p-4 font-inter text-body-md">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-lg bg-surface-variant flex items-center justify-center overflow-hidden shrink-0">
                        {p.imagen_url ? (
                          <img
                            src={urlArchivo(p.imagen_url)}
                            alt={p.nombre}
                            className="w-full h-full object-cover"
                          />
                        ) : (
                          <Icon name="restaurant_menu" className="text-lg text-on-surface-variant/40" />
                        )}
                      </div>
                      {p.nombre}
                    </div>
                  </td>
                  <td className="p-4 font-inter text-body-md text-on-surface-variant">{p.categoria}</td>
                  <td className="p-4 font-inter text-body-md">{formatPrecio(p.precio)}</td>
                  <td className="p-4">
                    <span
                      className={`inline-flex items-center px-2.5 py-0.5 rounded-full font-inter text-label-md ${
                        p.activo
                          ? 'bg-[#34A853]/15 text-[#1e7e34]'
                          : 'bg-error-container text-on-error-container'
                      }`}
                    >
                      {p.activo ? 'Activo' : 'Inactivo'}
                    </span>
                  </td>
                  <td className="p-4">
                    <div className="flex gap-2">
                      <button
                        onClick={() => navigate(`/dashboard/menu/${p.id}`)}
                        className="px-3 py-1.5 rounded-lg border border-outline-variant font-inter text-label-md hover:bg-surface-container-high"
                      >
                        Editar
                      </button>
                      {p.activo ? (
                        <button
                          onClick={() => handleDesactivar(p.id)}
                          className="px-3 py-1.5 rounded-lg border border-outline-variant font-inter text-label-md hover:bg-surface-container-high"
                        >
                          Desactivar
                        </button>
                      ) : (
                        <button
                          onClick={() => handleActivar(p.id)}
                          className="px-3 py-1.5 rounded-lg border border-[#34A853] text-[#1e7e34] font-inter text-label-md hover:bg-[#34A853]/10"
                        >
                          Activar
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default MenuManager;
