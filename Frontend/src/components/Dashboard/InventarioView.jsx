import { useEffect, useMemo, useState } from 'react';
import {
  listarInsumos,
  crearInsumo,
  actualizarInsumo,
  cambiarEstadoInsumo,
  listarUnidadesMedida,
  crearUnidadMedida,
} from '../../services/insumoService';
import { Modal } from '../Common/Modal';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';

const INSUMO_INICIAL = {
  nombre: '',
  tipo_insumo: '',
  unidad_medida_id: '',
  stock_actual: '',
  stock_minimo: '',
};

export function InventarioView() {
  const [insumos, setInsumos] = useState([]);
  const [unidades, setUnidades] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busqueda, setBusqueda] = useState('');
  const { addToast } = useToast();

  const [modalInsumo, setModalInsumo] = useState(false);
  const [formInsumo, setFormInsumo] = useState(INSUMO_INICIAL);
  const [insumoAEditar, setInsumoAEditar] = useState(null);
  const [guardando, setGuardando] = useState(false);

  const [modalUnidad, setModalUnidad] = useState(false);
  const [formUnidad, setFormUnidad] = useState({ nombre: '', abreviatura: '' });

  const cargar = async () => {
    setLoading(true);
    try {
      const [ins, unis] = await Promise.all([listarInsumos(), listarUnidadesMedida()]);
      setInsumos(ins);
      setUnidades(unis);
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al cargar inventario', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargar();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const insumosFiltrados = useMemo(() => {
    if (!busqueda.trim()) return insumos;
    const q = busqueda.trim().toLowerCase();
    return insumos.filter((i) => i.nombre.toLowerCase().includes(q));
  }, [insumos, busqueda]);

  const abrirEditar = (insumo) => {
    setInsumoAEditar(insumo);
    setFormInsumo({
      nombre: insumo.nombre,
      tipo_insumo: insumo.tipo_insumo || '',
      unidad_medida_id: insumo.unidad_medida_id,
      stock_actual: insumo.stock_actual,
      stock_minimo: insumo.stock_minimo,
    });
    setModalInsumo(true);
  };

  const abrirCrear = () => {
    setInsumoAEditar(null);
    setFormInsumo(INSUMO_INICIAL);
    setModalInsumo(true);
  };

  const handleGuardarInsumo = async (e) => {
    e.preventDefault();
    if (!formInsumo.unidad_medida_id) {
      addToast('Selecciona una unidad de medida', 'error');
      return;
    }

    setGuardando(true);
    const payload = {
      nombre: formInsumo.nombre,
      tipo_insumo: formInsumo.tipo_insumo || null,
      unidad_medida_id: Number(formInsumo.unidad_medida_id),
      stock_actual: Number(formInsumo.stock_actual) || 0,
      stock_minimo: Number(formInsumo.stock_minimo) || 0,
    };

    try {
      if (insumoAEditar) {
        await actualizarInsumo(insumoAEditar.id, payload);
        addToast('Insumo actualizado', 'success');
      } else {
        await crearInsumo(payload);
        addToast('Insumo creado', 'success');
      }
      setModalInsumo(false);
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al guardar el insumo', 'error');
    } finally {
      setGuardando(false);
    }
  };

  const handleToggleEstado = async (insumo) => {
    try {
      await cambiarEstadoInsumo(insumo.id, !insumo.activo);
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al actualizar insumo', 'error');
    }
  };

  const handleCrearUnidad = async (e) => {
    e.preventDefault();
    if (!formUnidad.nombre.trim() || !formUnidad.abreviatura.trim()) return;
    try {
      await crearUnidadMedida(formUnidad.nombre.trim(), formUnidad.abreviatura.trim());
      addToast('Unidad creada', 'success');
      setModalUnidad(false);
      setFormUnidad({ nombre: '', abreviatura: '' });
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al crear unidad', 'error');
    }
  };

  if (loading) return <Loading texto="Cargando inventario..." />;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
        <h1 className="font-montserrat text-display-lg text-on-surface">Inventario</h1>
        <div className="flex gap-2">
          <button
            onClick={() => setModalUnidad(true)}
            className="h-touch-target px-4 rounded-lg border border-outline-variant font-inter text-label-md flex items-center gap-2"
          >
            <Icon name="straighten" /> Unidad
          </button>
          <button
            onClick={abrirCrear}
            className="h-touch-target px-4 bg-primary text-on-primary rounded-lg font-inter text-label-md flex items-center gap-2 shadow-sm"
          >
            <Icon name="add" /> Insumo
          </button>
        </div>
      </div>

      <div className="relative max-w-sm">
        <Icon name="search" className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant" />
        <input
          type="text"
          placeholder="Buscar insumo..."
          value={busqueda}
          onChange={(e) => setBusqueda(e.target.value)}
          className="w-full pl-10 pr-4 h-touch-target rounded-lg border border-outline-variant bg-surface-container-lowest font-inter text-body-md"
        />
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {insumosFiltrados.map((insumo) => (
          <div
            key={insumo.id}
            className={`bg-surface-container-lowest border rounded-xl p-4 shadow-sm flex flex-col gap-2 ${
              insumo.stock_bajo ? 'border-error' : 'border-outline-variant'
            } ${!insumo.activo ? 'opacity-50' : ''}`}
          >
            <div className="flex justify-between items-start">
              <div>
                <div className="font-inter text-label-xl text-on-surface">{insumo.nombre}</div>
                {insumo.tipo_insumo && (
                  <div className="font-inter text-label-md text-on-surface-variant">
                    {insumo.tipo_insumo}
                  </div>
                )}
              </div>
              <button
                onClick={() => abrirEditar(insumo)}
                aria-label="Editar"
                className="text-on-surface-variant bg-transparent border-none cursor-pointer"
              >
                <Icon name="edit" className="text-lg" />
              </button>
            </div>

            <div className="flex items-center gap-2">
              <span
                className={`font-inter text-headline-md ${
                  insumo.stock_bajo ? 'text-error' : 'text-on-surface'
                }`}
              >
                {insumo.stock_actual}
              </span>
              <span className="font-inter text-body-md text-on-surface-variant">
                {insumo.unidad_medida}
              </span>
              {insumo.stock_bajo && (
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-error-container text-on-error-container font-inter text-label-md ml-auto">
                  <Icon name="warning" className="text-sm" /> Stock bajo
                </span>
              )}
            </div>

            <button
              onClick={() => handleToggleEstado(insumo)}
              className="mt-2 self-start px-3 py-1.5 rounded-lg border border-outline-variant font-inter text-label-md hover:bg-surface-container-high"
            >
              {insumo.activo ? 'Desactivar' : 'Activar'}
            </button>
          </div>
        ))}
      </div>

      <Modal
        isOpen={modalInsumo}
        onClose={() => setModalInsumo(false)}
        title={insumoAEditar ? 'Editar insumo' : 'Nuevo insumo'}
      >
        <form onSubmit={handleGuardarInsumo} className="flex flex-col gap-3">
          <input
            type="text"
            placeholder="Nombre"
            value={formInsumo.nombre}
            onChange={(e) => setFormInsumo({ ...formInsumo, nombre: e.target.value })}
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
          />
          <select
            value={formInsumo.tipo_insumo}
            onChange={(e) => setFormInsumo({ ...formInsumo, tipo_insumo: e.target.value })}
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
          >
            <option value="">Tipo (opcional)</option>
            <option value="Proteína">Proteína</option>
            <option value="Lácteo">Lácteo</option>
            <option value="Vegetal">Vegetal</option>
            <option value="Insumo Seco">Insumo Seco</option>
            <option value="Salsa/Aderezo">Salsa/Aderezo</option>
          </select>
          <select
            value={formInsumo.unidad_medida_id}
            onChange={(e) => setFormInsumo({ ...formInsumo, unidad_medida_id: e.target.value })}
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
          >
            <option value="">Selecciona unidad</option>
            {unidades.map((u) => (
              <option key={u.id} value={u.id}>
                {u.nombre} ({u.abreviatura})
              </option>
            ))}
          </select>
          <div className="grid grid-cols-2 gap-3">
            <input
              type="number"
              step="0.01"
              placeholder="Stock actual"
              value={formInsumo.stock_actual}
              onChange={(e) => setFormInsumo({ ...formInsumo, stock_actual: e.target.value })}
              className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
            />
            <input
              type="number"
              step="0.01"
              placeholder="Stock mínimo"
              value={formInsumo.stock_minimo}
              onChange={(e) => setFormInsumo({ ...formInsumo, stock_minimo: e.target.value })}
              className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
            />
          </div>
          <button
            type="submit"
            disabled={guardando}
            className="h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg disabled:opacity-50"
          >
            {guardando ? 'Guardando...' : insumoAEditar ? 'Guardar cambios' : 'Crear insumo'}
          </button>
        </form>
      </Modal>

      <Modal isOpen={modalUnidad} onClose={() => setModalUnidad(false)} title="Nueva unidad de medida">
        <form onSubmit={handleCrearUnidad} className="flex flex-col gap-3">
          <input
            type="text"
            placeholder="Nombre (ej: Kilogramos)"
            value={formUnidad.nombre}
            onChange={(e) => setFormUnidad({ ...formUnidad, nombre: e.target.value })}
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
          />
          <input
            type="text"
            placeholder="Abreviatura (ej: kg)"
            value={formUnidad.abreviatura}
            onChange={(e) => setFormUnidad({ ...formUnidad, abreviatura: e.target.value })}
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
          />
          <button
            type="submit"
            className="h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg"
          >
            Crear unidad
          </button>
        </form>
      </Modal>
    </div>
  );
}

export default InventarioView;
