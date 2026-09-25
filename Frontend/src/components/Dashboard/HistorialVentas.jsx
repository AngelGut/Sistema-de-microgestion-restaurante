import { useEffect, useMemo, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { listarCuentasCerradas } from '../../services/cuentaService';
import { obtenerCancelaciones } from '../../services/reporteService';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatPrecio, formatFechaHora, parseFechaUTC } from '../../utils/formatters';
import { METODOS_PAGO } from '../../utils/constants';

const OPCIONES_METODO = [
  { valor: 'todos', label: 'Todos' },
  { valor: METODOS_PAGO.EFECTIVO, label: 'Efectivo' },
  { valor: METODOS_PAGO.TARJETA, label: 'Tarjeta' },
  { valor: METODOS_PAGO.TRANSFERENCIA, label: 'Transferencia' },
];

export function HistorialVentas() {
  const location = useLocation();
  const navigate = useNavigate();
  const [ventas, setVentas] = useState([]);
  const [cancelaciones, setCancelaciones] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busqueda, setBusqueda] = useState('');
  const [mesaFiltro, setMesaFiltro] = useState('todas');
  const [metodoFiltro, setMetodoFiltro] = useState('todos');
  const [fechaDesde, setFechaDesde] = useState('');
  const [fechaHasta, setFechaHasta] = useState('');
  // Al venir desde "Ver detalle" de un cierre de caja (HistorialCaja.jsx),
  // llega un rango preciso {desde, hasta} por navigate(state) — desde es
  // exclusivo (cierre anterior) y hasta inclusivo (este cierre), igual que
  // el rango que arma cierre_caja_service al calcular un cierre.
  const [rangoCierre, setRangoCierre] = useState(location.state || null);
  const { addToast } = useToast();

  useEffect(() => {
    Promise.all([listarCuentasCerradas(), obtenerCancelaciones()])
      .then(([v, c]) => {
        setVentas(v.slice().reverse());
        setCancelaciones(c);
      })
      .catch((err) => addToast(err.response?.data?.detail || 'Error al cargar historial', 'error'))
      .finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const mesasDisponibles = useMemo(() => {
    const nums = new Set(ventas.filter((v) => v.mesa_id != null).map((v) => v.mesa_id));
    return Array.from(nums).sort((a, b) => a - b);
  }, [ventas]);

  const ventasFiltradas = useMemo(() => {
    const q = busqueda.trim().toLowerCase();
    const desde = fechaDesde ? new Date(`${fechaDesde}T00:00:00`) : null;
    const hasta = fechaHasta ? new Date(`${fechaHasta}T23:59:59.999`) : null;
    const cierreDesde = rangoCierre?.desde ? parseFechaUTC(rangoCierre.desde) : null;
    const cierreHasta = rangoCierre?.hasta ? parseFechaUTC(rangoCierre.hasta) : null;

    return ventas.filter((v) => {
      if (q && !v.nombre_cliente.toLowerCase().includes(q)) return false;
      if (mesaFiltro !== 'todas' && String(v.mesa_id) !== mesaFiltro) return false;
      if (metodoFiltro !== 'todos' && v.metodo_pago !== metodoFiltro) return false;
      if (v.closed_at) {
        const cerrada = parseFechaUTC(v.closed_at);
        if (desde && cerrada < desde) return false;
        if (hasta && cerrada > hasta) return false;
        if (cierreDesde && cerrada <= cierreDesde) return false;
        if (cierreHasta && cerrada > cierreHasta) return false;
      }
      return true;
    });
  }, [ventas, busqueda, mesaFiltro, metodoFiltro, fechaDesde, fechaHasta, rangoCierre]);

  const hayFiltrosActivos =
    busqueda.trim() || mesaFiltro !== 'todas' || metodoFiltro !== 'todos' || fechaDesde || fechaHasta;

  const limpiarFiltros = () => {
    setBusqueda('');
    setMesaFiltro('todas');
    setMetodoFiltro('todos');
    setFechaDesde('');
    setFechaHasta('');
  };

  const limpiarRangoCierre = () => {
    setRangoCierre(null);
    navigate(location.pathname, { replace: true });
  };

  if (loading) return <Loading texto="Cargando historial de ventas..." />;

  return (
    <div className="flex flex-col gap-8">
      <h1 className="font-montserrat text-display-lg text-on-surface">Historial y Auditoría de Ventas</h1>

      <div>
        <h2 className="font-montserrat text-headline-md text-on-surface mb-3">Cuentas cerradas</h2>

        {rangoCierre && (
          <div className="bg-secondary-container/30 border border-secondary-container rounded-lg px-4 py-3 mb-4 flex flex-wrap items-center justify-between gap-3">
            <span className="font-inter text-body-md text-on-surface flex items-center gap-2">
              <Icon name="point_of_sale" className="text-[20px]" />
              Mostrando solo las ventas del cierre de caja del{' '}
              {rangoCierre.desde
                ? `${formatFechaHora(rangoCierre.desde)} al ${formatFechaHora(rangoCierre.hasta)}`
                : `${formatFechaHora(rangoCierre.hasta)} (primer cierre)`}
            </span>
            <button
              onClick={limpiarRangoCierre}
              className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md flex items-center gap-2 bg-surface-container-lowest hover:bg-surface-container-high"
            >
              <Icon name="close" className="text-[18px]" /> Ver todas las ventas
            </button>
          </div>
        )}

        {/* Filtros */}
        {!rangoCierre && (
        <div className="flex flex-col md:flex-row flex-wrap gap-3 mb-4">
          <div className="relative flex-1 min-w-[200px]">
            <Icon
              name="search"
              className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant"
            />
            <input
              type="text"
              value={busqueda}
              onChange={(e) => setBusqueda(e.target.value)}
              placeholder="Buscar por cliente..."
              className="w-full h-touch-target pl-10 pr-4 border border-outline-variant rounded-lg font-inter text-body-md bg-surface-container-lowest"
            />
          </div>

          <div className="relative">
            <select
              value={mesaFiltro}
              onChange={(e) => setMesaFiltro(e.target.value)}
              className="h-touch-target w-full md:w-40 pl-4 pr-10 appearance-none border border-outline-variant rounded-lg font-inter text-body-md bg-surface-container-lowest"
            >
              <option value="todas">Todas las mesas</option>
              {mesasDisponibles.map((m) => (
                <option key={m} value={String(m)}>
                  Mesa {m}
                </option>
              ))}
            </select>
            <Icon
              name="expand_more"
              className="absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none text-on-surface-variant"
            />
          </div>

          <div className="relative">
            <select
              value={metodoFiltro}
              onChange={(e) => setMetodoFiltro(e.target.value)}
              className="h-touch-target w-full md:w-44 pl-4 pr-10 appearance-none border border-outline-variant rounded-lg font-inter text-body-md bg-surface-container-lowest"
            >
              {OPCIONES_METODO.map((o) => (
                <option key={o.valor} value={o.valor}>
                  {o.label}
                </option>
              ))}
            </select>
            <Icon
              name="expand_more"
              className="absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none text-on-surface-variant"
            />
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center gap-2">
            <input
              type="date"
              value={fechaDesde}
              onChange={(e) => setFechaDesde(e.target.value)}
              className="w-full sm:w-auto h-touch-target px-3 border border-outline-variant rounded-lg font-inter text-body-md bg-surface-container-lowest"
            />
            <span className="font-inter text-body-md text-on-surface-variant">a</span>
            <input
              type="date"
              value={fechaHasta}
              onChange={(e) => setFechaHasta(e.target.value)}
              className="w-full sm:w-auto h-touch-target px-3 border border-outline-variant rounded-lg font-inter text-body-md bg-surface-container-lowest"
            />
          </div>

          {hayFiltrosActivos && (
            <button
              onClick={limpiarFiltros}
              className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md flex items-center gap-2 bg-surface-container-lowest hover:bg-surface-container-high"
            >
              <Icon name="close" className="text-[18px]" /> Limpiar
            </button>
          )}
        </div>
        )}

        {ventas.length === 0 ? (
          <p className="font-inter text-body-md text-on-surface-variant">
            Aún no hay ventas cerradas.
          </p>
        ) : (
          <div className="bg-surface-container-lowest border border-outline-variant rounded-xl overflow-x-auto shadow-sm">
            <table className="w-full min-w-[760px] border-collapse">
              <thead>
                <tr className="text-left bg-surface-container-low">
                  <th className="p-4 font-inter text-label-md text-on-surface-variant">#</th>
                  <th className="p-4 font-inter text-label-md text-on-surface-variant">Cliente</th>
                  <th className="p-4 font-inter text-label-md text-on-surface-variant">Mesa</th>
                  <th className="p-4 font-inter text-label-md text-on-surface-variant">Método de pago</th>
                  <th className="p-4 font-inter text-label-md text-on-surface-variant">Hora</th>
                  <th className="p-4 font-inter text-label-md text-on-surface-variant">Total</th>
                </tr>
              </thead>
              <tbody>
                {ventasFiltradas.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="p-8 text-center font-inter text-body-md text-on-surface-variant">
                      Ninguna venta coincide con la búsqueda/filtros.
                    </td>
                  </tr>
                ) : (
                  ventasFiltradas.map((v) => (
                    <tr key={v.id} className="border-t border-outline-variant">
                      <td className="p-4 font-inter text-body-md text-on-surface-variant">#{v.id}</td>
                      <td className="p-4 font-inter text-body-md">{v.nombre_cliente}</td>
                      <td className="p-4 font-inter text-body-md">{v.mesa_id ?? '—'}</td>
                      <td className="p-4 font-inter text-body-md capitalize">{v.metodo_pago || '—'}</td>
                      <td className="p-4 font-inter text-body-md text-on-surface-variant">
                        {v.closed_at ? formatFechaHora(v.closed_at) : '—'}
                      </td>
                      <td className="p-4 font-inter text-label-xl text-primary">
                        {formatPrecio(v.total)}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div>
        <h2 className="font-montserrat text-headline-md text-on-surface mb-3 flex items-center gap-2">
          <Icon name="report" className="text-error" />
          Auditoría de cancelaciones
        </h2>
        {!cancelaciones || cancelaciones.items.length === 0 ? (
          <p className="font-inter text-body-md text-on-surface-variant">
            No hubo cancelaciones hoy.
          </p>
        ) : (
          <>
            <p className="font-inter text-body-md text-on-surface-variant mb-3">
              {cancelaciones.total_cancelaciones} cancelación(es) ·{' '}
              <span className="text-error font-semibold">
                -{formatPrecio(cancelaciones.monto_total_cancelado)}
              </span>{' '}
              perdidos hoy
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {cancelaciones.items.map((item) => (
                <div
                  key={item.pedido_id}
                  className="bg-error-container/40 border border-error rounded-xl p-4 flex flex-col gap-1"
                >
                  <div className="flex flex-wrap justify-between gap-2">
                    <span className="font-inter text-label-xl">{item.producto}</span>
                    <span className="font-inter text-label-xl text-error">
                      -{formatPrecio(item.monto)}
                    </span>
                  </div>
                  <div className="font-inter text-body-md text-on-surface-variant">
                    {item.motivo}
                  </div>
                  <div className="font-inter text-label-md text-on-surface-variant">
                    {item.cancelado_por} · {item.hora}
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export default HistorialVentas;
