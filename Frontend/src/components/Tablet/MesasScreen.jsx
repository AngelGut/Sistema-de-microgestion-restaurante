import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMesas } from '../../hooks/useMesas';
import { useCuentasAbiertas } from '../../hooks/useCuentasAbiertas';
import { useMesasBasePath } from '../../hooks/useMesasBasePath';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { formatPrecio, minutosDesde } from '../../utils/formatters';

const UMBRAL_ALERTA_MIN = 45;

function TableCard({ mesa, minutosOcupada, onClick }) {
  if (mesa.estado === 'mantenimiento') {
    return (
      <div className="relative bg-surface-container border border-outline-variant rounded-xl p-4 flex flex-col items-center justify-center aspect-square opacity-50">
        <Icon name="build" className="text-on-surface-variant" />
        <span className="font-inter text-body-md text-on-surface-variant mt-2">
          Mesa {mesa.numero}
        </span>
      </div>
    );
  }

  const ocupada = mesa.estado === 'ocupada';
  const alerta = ocupada && minutosOcupada >= UMBRAL_ALERTA_MIN;

  const base =
    'relative rounded-xl p-4 flex flex-col items-center justify-center aspect-square shadow-sm hover:shadow-md transition-all active:scale-95 group overflow-hidden';

  if (!ocupada) {
    return (
      <button
        onClick={onClick}
        className={`${base} bg-surface border border-outline-variant hover:border-primary hover:bg-surface-container-low`}
      >
        <span className="font-montserrat text-display-lg text-on-surface-variant group-hover:text-primary transition-colors">
          {mesa.numero}
        </span>
        <div className="mt-2 text-green-600 font-inter text-label-md px-2 py-1 rounded-full flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
          <Icon name="add" className="text-[16px]" /> Abrir
        </div>
      </button>
    );
  }

  return (
    <button
      onClick={onClick}
      className={`${base} ${
        alerta
          ? 'bg-error-container border-2 border-error'
          : 'bg-orange-50 border-2 border-orange-400'
      }`}
    >
      <div className={`absolute top-0 left-0 w-full h-1 ${alerta ? 'bg-error' : 'bg-orange-500'}`} />
      <span
        className={`font-montserrat text-display-lg group-hover:scale-110 transition-transform ${
          alerta ? 'text-on-error-container' : 'text-orange-900'
        }`}
      >
        {mesa.numero}
      </span>
      <div
        className={`mt-2 font-inter text-label-md px-2 py-1 rounded-full flex items-center gap-1 ${
          alerta ? 'bg-error text-on-error animate-pulse' : 'bg-orange-200 text-orange-900'
        }`}
      >
        <Icon name={alerta ? 'warning' : 'schedule'} className="text-[16px]" />
        {minutosOcupada}m
      </div>
      <span
        className={`font-inter text-body-md mt-2 font-medium truncate w-full text-center ${
          alerta ? 'text-on-error-container' : 'text-orange-800'
        }`}
      >
        Mesa {mesa.numero}
      </span>
    </button>
  );
}

export function MesasScreen() {
  const { mesas, loading: loadingMesas } = useMesas();
  const { cuentas, loading: loadingCuentas } = useCuentasAbiertas();
  const [busqueda, setBusqueda] = useState('');
  const navigate = useNavigate();
  const base = useMesasBasePath();

  const minutosPorMesa = useMemo(() => {
    const primerCuentaPorMesa = {};
    for (const cuenta of cuentas) {
      const actual = primerCuentaPorMesa[cuenta.mesa_id];
      if (!actual || cuenta.created_at < actual) {
        primerCuentaPorMesa[cuenta.mesa_id] = cuenta.created_at;
      }
    }
    const resultado = {};
    for (const [mesaId, createdAt] of Object.entries(primerCuentaPorMesa)) {
      resultado[mesaId] = minutosDesde(createdAt);
    }
    return resultado;
  }, [cuentas]);

  const cuentasFiltradas = useMemo(() => {
    if (!busqueda.trim()) return cuentas;
    const q = busqueda.trim().toLowerCase();
    return cuentas.filter(
      (c) =>
        c.nombre_cliente.toLowerCase().includes(q) ||
        String(c.mesa_id).includes(q)
    );
  }, [cuentas, busqueda]);

  if (loadingMesas) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <Loading texto="Cargando mesas..." />
      </div>
    );
  }

  return (
    <>
      {/* Grid de mesas */}
      <section className="flex-none md:flex-1 overflow-visible md:overflow-y-auto p-margin-mobile md:p-margin-tablet">
        <div className="flex flex-col sm:flex-row justify-between sm:items-end gap-4 mb-6">
          <div>
            <h2 className="font-montserrat text-headline-lg text-on-surface">Mesas</h2>
            <p className="font-inter text-body-md text-on-surface-variant mt-1">
              Selecciona una mesa para gestionar su cuenta.
            </p>
          </div>
          <div className="hidden sm:flex items-center gap-4">
            <div className="flex items-center gap-2">
              <span className="w-4 h-4 rounded-full bg-green-100 border border-green-300" />
              <span className="font-inter text-label-md text-on-surface-variant">Libre</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-4 h-4 rounded-full bg-orange-100 border border-orange-400" />
              <span className="font-inter text-label-md text-on-surface-variant">Ocupada</span>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-gutter">
          {mesas.map((mesa) => (
            <TableCard
              key={mesa.id}
              mesa={mesa}
              minutosOcupada={minutosPorMesa[mesa.id] || 0}
              onClick={() => navigate(`${base}/mesa/${mesa.id}`)}
            />
          ))}
        </div>
      </section>

      {/* Panel de cuentas activas */}
      <aside className="w-full md:w-[320px] bg-surface border-t md:border-t-0 md:border-l border-outline-variant flex flex-col h-auto md:h-full min-h-[24rem] shrink-0 shadow-[-4px_0_15px_rgba(0,0,0,0.03)] z-10">
        <div className="p-4 border-b border-outline-variant flex justify-between items-center bg-surface-container-low">
          <h3 className="font-montserrat text-headline-md text-on-surface flex items-center gap-2">
            <Icon name="receipt_long" className="text-primary" /> Cuentas Activas
          </h3>
        </div>
        <div className="p-4 border-b border-outline-variant">
          <div className="relative flex items-center">
            <Icon name="search" className="absolute left-3 text-on-surface-variant" />
            <input
              type="text"
              placeholder="Buscar por nombre o #..."
              value={busqueda}
              onChange={(e) => setBusqueda(e.target.value)}
              className="w-full pl-10 pr-4 py-3 rounded-lg border border-outline-variant focus:border-primary focus:ring-1 focus:ring-primary bg-surface-container-lowest font-inter text-body-md text-on-surface h-touch-target"
            />
          </div>
        </div>
        <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-3">
          {loadingCuentas ? (
            <Loading texto="Cargando cuentas..." />
          ) : cuentasFiltradas.length === 0 ? (
            <p className="font-inter text-body-md text-on-surface-variant text-center mt-4">
              No hay cuentas activas
            </p>
          ) : (
            cuentasFiltradas.map((cuenta) => (
              <button
                key={cuenta.id}
                onClick={() => navigate(`${base}/cuenta/${cuenta.id}`)}
                className="w-full text-left bg-surface-container-lowest border border-outline-variant rounded-xl p-3 flex flex-col gap-2 hover:border-primary hover:shadow-sm transition-all active:scale-95 relative overflow-hidden"
              >
                <div className="absolute left-0 top-0 bottom-0 w-1 bg-orange-400" />
                <div className="flex justify-between items-start pl-2">
                  <span className="font-inter text-label-xl text-on-surface">
                    {cuenta.nombre_cliente} - Mesa {cuenta.mesa_id}
                  </span>
                </div>
                <div className="flex justify-between items-center pl-2 w-full">
                  <span className="font-inter text-body-md text-on-surface-variant">
                    {minutosDesde(cuenta.created_at)}m
                  </span>
                  <span className="font-inter text-ticket-item text-primary">
                    {formatPrecio(cuenta.total)}
                  </span>
                </div>
              </button>
            ))
          )}
        </div>
      </aside>
    </>
  );
}

export default MesasScreen;
