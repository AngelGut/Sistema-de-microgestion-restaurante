import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { listarHistorialCaja } from '../../services/cajaService';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatPrecio, formatFechaHora } from '../../utils/formatters';

export function HistorialCaja() {
  const [cierres, setCierres] = useState([]);
  const [loading, setLoading] = useState(true);
  const { addToast } = useToast();
  const navigate = useNavigate();

  useEffect(() => {
    listarHistorialCaja()
      .then(setCierres)
      .catch((err) => addToast(err.response?.data?.detail || 'Error al cargar historial', 'error'))
      .finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Los cierres vienen ordenados del más reciente al más antiguo. Un cierre
  // agrupa las cuentas cerradas después del cierre anterior (exclusivo) y
  // hasta su propia fecha (inclusive) — no hay un cuenta_ids guardado, así
  // que reconstruimos ese rango a partir de los dos timestamps.
  const handleVerDetalle = (index) => {
    const cierre = cierres[index];
    const anterior = cierres[index + 1];
    navigate('/dashboard/ventas', {
      state: { desde: anterior?.created_at || null, hasta: cierre.created_at },
    });
  };

  if (loading) return <Loading texto="Cargando historial..." />;

  return (
    <div className="flex flex-col gap-6">
      <h1 className="font-montserrat text-display-lg text-on-surface">Historial de Cierres</h1>

      {cierres.length === 0 ? (
        <p className="font-inter text-body-md text-on-surface-variant">
          Todavía no hay cierres de caja registrados.
        </p>
      ) : (
        <div className="bg-surface-container-lowest border border-outline-variant rounded-xl overflow-x-auto shadow-sm">
          <table className="w-full min-w-[950px] border-collapse">
            <thead>
              <tr className="text-left bg-surface-container-low">
                <th className="p-4 font-inter text-label-md text-on-surface-variant">Fecha</th>
                <th className="p-4 font-inter text-label-md text-on-surface-variant">Cajero</th>
                <th className="p-4 font-inter text-label-md text-on-surface-variant">Efectivo</th>
                <th className="p-4 font-inter text-label-md text-on-surface-variant">Tarjeta</th>
                <th className="p-4 font-inter text-label-md text-on-surface-variant">Transferencia</th>
                <th className="p-4 font-inter text-label-md text-on-surface-variant">Propinas</th>
                <th className="p-4 font-inter text-label-md text-on-surface-variant">Total</th>
                <th className="p-4" />
              </tr>
            </thead>
            <tbody>
              {cierres.map((c, index) => (
                <tr key={c.id} className="border-t border-outline-variant">
                  <td className="p-4 font-inter text-body-md">{formatFechaHora(c.created_at)}</td>
                  <td className="p-4 font-inter text-body-md text-on-surface-variant">
                    {c.cajero || '—'}
                  </td>
                  <td className="p-4 font-inter text-body-md">{formatPrecio(c.total_efectivo)}</td>
                  <td className="p-4 font-inter text-body-md">{formatPrecio(c.total_tarjeta)}</td>
                  <td className="p-4 font-inter text-body-md">
                    {formatPrecio(c.total_transferencia)}
                  </td>
                  <td className="p-4 font-inter text-body-md text-[#1e7e34]">
                    {formatPrecio(c.total_propinas)}
                  </td>
                  <td className="p-4 font-inter text-label-xl text-primary">
                    {formatPrecio(c.total_recaudado)}
                  </td>
                  <td className="p-4">
                    <button
                      onClick={() => handleVerDetalle(index)}
                      className="px-3 py-1.5 rounded-lg border border-outline-variant font-inter text-label-md flex items-center gap-1 hover:bg-surface-container-high whitespace-nowrap"
                    >
                      <Icon name="visibility" className="text-[18px]" /> Ver detalle
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default HistorialCaja;
