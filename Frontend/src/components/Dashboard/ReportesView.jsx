import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  obtenerResumen,
  obtenerTendenciaVentas,
  obtenerActividadReciente,
} from '../../services/reporteService';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatPrecio } from '../../utils/formatters';

const UMBRAL_COCINA_OK_MIN = 15;

const ESTADO_BADGE = {
  Pendiente: 'bg-yellow-400 text-black',
  Proceso: 'bg-orange-500 text-white',
  Entregado: 'bg-green-600 text-white',
};

const RANK_BG = ['bg-tertiary-container text-on-tertiary-container', 'bg-surface-container-high text-on-surface-variant'];

export function ReportesView() {
  const navigate = useNavigate();
  const { addToast } = useToast();
  const [periodo, setPeriodo] = useState('hoy');
  const [resumen, setResumen] = useState(null);
  const [tendencia, setTendencia] = useState([]);
  const [actividad, setActividad] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelado = false;
    setLoading(true);

    Promise.all([obtenerResumen(periodo), obtenerTendenciaVentas(), obtenerActividadReciente()])
      .then(([r, t, a]) => {
        if (cancelado) return;
        setResumen(r);
        setTendencia(t);
        setActividad(a);
      })
      .catch((err) => {
        if (cancelado) return;
        addToast(err.response?.data?.detail || 'Error al cargar el dashboard', 'error');
      })
      .finally(() => {
        if (!cancelado) setLoading(false);
      });

    return () => {
      cancelado = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [periodo]);

  if (loading || !resumen) return <Loading texto="Cargando dashboard..." />;

  const maxVenta = Math.max(...tendencia.map((d) => d.ventas), 1);
  const cocinaOk = resumen.tiempo_promedio_cocina <= UMBRAL_COCINA_OK_MIN;
  const delta = resumen.delta_ventas_pct;

  return (
    <div className="flex flex-col gap-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <h1 className="font-montserrat text-display-lg text-on-surface">Dashboard</h1>
        <div className="relative">
          <select
            value={periodo}
            onChange={(e) => setPeriodo(e.target.value)}
            className="appearance-none bg-surface-container-lowest border border-outline-variant text-on-surface font-inter text-body-md rounded-lg pl-4 pr-10 py-3 shadow-sm focus:outline-none focus:ring-2 focus:ring-primary min-h-[48px] min-w-[200px]"
          >
            <option value="hoy">Hoy</option>
            <option value="semana">Últimos 7 días</option>
            <option value="mes">Este Mes</option>
          </select>
          <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center px-2 text-on-surface-variant">
            <Icon name="expand_more" />
          </div>
        </div>
      </div>

      {/* Metrics Bento Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {/* Ventas */}
        <div className="bg-surface-container-lowest border border-outline-variant rounded-2xl p-6 shadow-sm flex flex-col gap-2 relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:scale-110 transition-transform duration-300">
            <Icon name="payments" className="text-[64px] text-primary" />
          </div>
          <span className="font-inter text-label-md text-on-surface-variant uppercase tracking-wider">
            Ventas {periodo === 'hoy' ? 'Hoy' : periodo === 'semana' ? '(7 días)' : '(Mes)'}
          </span>
          <div className="font-montserrat text-display-lg text-on-surface mt-2">
            {formatPrecio(resumen.ventas_totales)}
          </div>
          <div
            className={`flex items-center gap-1 font-inter text-body-md text-sm mt-auto ${
              delta >= 0 ? 'text-primary' : 'text-error'
            }`}
          >
            <Icon name={delta >= 0 ? 'trending_up' : 'trending_down'} className="text-[16px]" />
            <span>
              {delta >= 0 ? '+' : ''}
              {delta}% vs período anterior
            </span>
          </div>
        </div>

        {/* Tiempo cocina */}
        <div className="bg-surface-container-lowest border border-outline-variant rounded-2xl p-6 shadow-sm flex flex-col gap-2 relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:scale-110 transition-transform duration-300">
            <Icon name="timer" className="text-[64px] text-secondary" />
          </div>
          <span className="font-inter text-label-md text-on-surface-variant uppercase tracking-wider">
            Tiempo Promedio Cocina
          </span>
          <div className="font-montserrat text-display-lg text-on-surface mt-2">
            {resumen.tiempo_promedio_cocina}
            <span className="font-montserrat text-headline-md text-on-surface-variant ml-1">min</span>
          </div>
          <div
            className={`flex items-center gap-1 font-inter text-body-md text-sm mt-auto ${
              cocinaOk ? 'text-secondary' : 'text-error'
            }`}
          >
            <Icon name={cocinaOk ? 'check_circle' : 'warning'} className="text-[16px]" />
            <span>{cocinaOk ? 'Óptimo' : 'Alerta'}</span>
          </div>
        </div>

        {/* Pedidos activos */}
        <div className="bg-primary text-on-primary rounded-2xl p-6 shadow-[0_4px_12px_rgba(158,61,0,0.25)] flex flex-col gap-2 relative overflow-hidden group sm:col-span-2 lg:col-span-1">
          <div className="absolute top-0 right-0 p-4 opacity-20 group-hover:scale-110 transition-transform duration-300">
            <Icon name="receipt_long" className="text-[64px]" />
          </div>
          <span className="font-inter text-label-md text-primary-fixed uppercase tracking-wider">
            Pedidos Activos
          </span>
          <div className="font-montserrat text-display-lg mt-2">{resumen.pedidos_activos.total}</div>
          <div className="mt-auto pt-4 flex gap-2 flex-wrap">
            <span className="bg-surface/20 px-3 py-1 rounded-full font-inter text-label-md text-xs">
              {resumen.pedidos_activos.en_cocina} en cocina
            </span>
            <span className="bg-surface/20 px-3 py-1 rounded-full font-inter text-label-md text-xs">
              {resumen.pedidos_activos.en_mesa} en mesa
            </span>
          </div>
        </div>
      </div>

      {/* Charts Area */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Tendencia de ventas */}
        <div className="bg-surface-container-lowest border border-outline-variant rounded-2xl p-6 shadow-sm flex flex-col h-80">
          <h3 className="font-montserrat text-headline-md text-on-surface mb-6">Tendencia de Ventas</h3>
          <div className="flex-1 flex items-end justify-between gap-2 px-2 pb-4 border-b border-outline-variant relative">
            <div className="absolute inset-0 flex flex-col justify-between pointer-events-none opacity-20">
              <div className="border-t border-outline-variant w-full" />
              <div className="border-t border-outline-variant w-full" />
              <div className="border-t border-outline-variant w-full" />
            </div>
            {tendencia.map((d, i) => {
              const esHoy = i === tendencia.length - 1;
              const alturaPct = Math.max((d.ventas / maxVenta) * 100, 3);
              return (
                <div
                  key={d.fecha}
                  title={`${d.dia}: ${formatPrecio(d.ventas)}`}
                  className={`w-1/6 rounded-t-sm relative group transition-colors ${
                    esHoy
                      ? 'bg-primary hover:bg-primary/90 shadow-[0_0_10px_rgba(158,61,0,0.3)]'
                      : 'bg-secondary-container hover:bg-secondary'
                  }`}
                  style={{ height: `${alturaPct}%` }}
                >
                  <div className="absolute -top-8 left-1/2 -translate-x-1/2 bg-on-surface text-surface px-2 py-1 rounded text-xs whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity">
                    {d.dia}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Top productos */}
        <div className="bg-surface-container-lowest border border-outline-variant rounded-2xl p-6 shadow-sm flex flex-col h-80">
          <h3 className="font-montserrat text-headline-md text-on-surface mb-4">Productos más vendidos</h3>
          {resumen.top_productos.length === 0 ? (
            <p className="font-inter text-body-md text-on-surface-variant">Sin ventas en este período</p>
          ) : (
            <div className="flex flex-col gap-2 overflow-y-auto pr-2">
              {resumen.top_productos.map((p, i) => (
                <div
                  key={p.producto}
                  className="flex items-center gap-4 p-3 hover:bg-surface-container transition-colors rounded-xl"
                >
                  <div
                    className={`w-12 h-12 rounded-lg flex items-center justify-center font-inter text-label-xl shrink-0 ${
                      RANK_BG[i] || RANK_BG[1]
                    }`}
                  >
                    {i + 1}
                  </div>
                  <div className="flex-1 min-w-0">
                    <h4 className="font-inter text-body-lg text-on-surface font-semibold truncate">
                      {p.producto}
                    </h4>
                    <p className="font-inter text-body-md text-on-surface-variant text-sm">
                      {p.cantidad} unidades
                    </p>
                  </div>
                  <div className="font-montserrat text-headline-md text-primary text-lg shrink-0">
                    {formatPrecio(p.ingresos)}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Actividad reciente */}
      <div className="bg-surface-container-lowest border border-outline-variant rounded-2xl overflow-hidden shadow-sm">
        <div className="p-4 sm:p-6 border-b border-outline-variant flex flex-col sm:flex-row justify-between sm:items-center gap-3">
          <h3 className="font-montserrat text-headline-md text-on-surface">Actividad Reciente (Mesas)</h3>
          <button
            onClick={() => navigate('/dashboard/ventas')}
            className="text-primary font-inter text-label-md hover:underline bg-transparent border-none cursor-pointer"
          >
            Ver todo
          </button>
        </div>
        {actividad.length === 0 ? (
          <p className="p-6 font-inter text-body-md text-on-surface-variant">
            No hay mesas activas en este momento.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[680px] text-left border-collapse">
              <thead>
                <tr className="bg-surface-container-low text-on-surface-variant font-inter text-label-md uppercase tracking-wider">
                  <th className="p-4 font-semibold">Mesa</th>
                  <th className="p-4 font-semibold">Cliente</th>
                  <th className="p-4 font-semibold">Tiempo</th>
                  <th className="p-4 font-semibold">Total</th>
                  <th className="p-4 font-semibold">Estado</th>
                </tr>
              </thead>
              <tbody className="font-inter text-body-md text-on-surface">
                {actividad.map((a) => (
                  <tr
                    key={a.cuenta_id}
                    className="border-b border-outline-variant last:border-0 hover:bg-surface-container-highest transition-colors"
                  >
                    <td className="p-4 font-inter text-ticket-item">#{a.mesa ?? '—'}</td>
                    <td className="p-4">{a.cliente}</td>
                    <td
                      className={`p-4 ${
                        a.tiempo_minutos >= UMBRAL_COCINA_OK_MIN * 3
                          ? 'text-error font-semibold'
                          : 'text-on-surface-variant'
                      }`}
                    >
                      {a.tiempo_minutos} min
                    </td>
                    <td className="p-4 font-semibold">{formatPrecio(a.total)}</td>
                    <td className="p-4">
                      <span
                        className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wide ${
                          ESTADO_BADGE[a.estado]
                        }`}
                      >
                        {a.estado}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default ReportesView;
