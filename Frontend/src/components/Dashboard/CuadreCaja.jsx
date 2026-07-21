import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { obtenerTotalesPendientes, cerrarCaja } from '../../services/cajaService';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatPrecio, formatFechaHora } from '../../utils/formatters';

function TotalCard({ label, valor, icon }) {
  return (
    <div className="bg-surface-container-lowest border border-outline-variant rounded-xl p-6 shadow-sm flex flex-col gap-2">
      <span className="font-inter text-label-md text-on-surface-variant flex items-center gap-2">
        <Icon name={icon} className="text-lg" /> {label}
      </span>
      <span className="font-montserrat text-headline-md text-on-surface">{formatPrecio(valor)}</span>
    </div>
  );
}

export function CuadreCaja() {
  const [totales, setTotales] = useState(null);
  const [loading, setLoading] = useState(true);
  const [cerrando, setCerrando] = useState(false);
  const { addToast } = useToast();
  const navigate = useNavigate();

  const cargar = async () => {
    setLoading(true);
    try {
      const data = await obtenerTotalesPendientes();
      setTotales(data);
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al cargar totales', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargar();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleCerrar = async () => {
    setCerrando(true);
    try {
      await cerrarCaja();
      addToast('Caja cerrada correctamente', 'success');
      cargar();
    } catch (err) {
      addToast(err.response?.data?.detail || 'No se pudo cerrar la caja', 'error');
    } finally {
      setCerrando(false);
    }
  };

  if (loading) return <Loading texto="Cargando caja..." />;
  if (!totales) return null;

  return (
    <div className="flex flex-col gap-6 max-w-3xl">
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
        <div>
          <h1 className="font-montserrat text-display-lg text-on-surface">Cuadre de Caja</h1>
          <p className="font-inter text-body-md text-on-surface-variant mt-1">
            {formatFechaHora(new Date().toISOString())}
          </p>
        </div>
        <button
          onClick={() => navigate('/dashboard/caja/historial')}
          className="h-touch-target px-4 rounded-lg border border-outline-variant font-inter text-label-md flex items-center gap-2"
        >
          <Icon name="history" /> Historial Caja
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <TotalCard label="Efectivo" valor={totales.efectivo} icon="payments" />
        <TotalCard label="Tarjeta" valor={totales.tarjeta} icon="credit_card" />
        <TotalCard label="Transferencia" valor={totales.transferencia} icon="account_balance" />
        <TotalCard label="Otros" valor={totales.otros} icon="more_horiz" />
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="bg-primary-container border border-primary rounded-xl p-6 shadow-sm flex flex-col justify-center">
          <div className="font-inter text-label-md text-on-primary-container">Total recaudado</div>
          <div className="font-montserrat text-display-lg text-on-primary-container">
            {formatPrecio(totales.total_recaudado)}
          </div>
          <div className="font-inter text-body-md text-on-primary-container mt-1">
            {totales.cuentas_incluidas} cuenta(s) por cerrar
          </div>
        </div>

        <div className="bg-secondary-container border border-secondary rounded-xl p-6 shadow-sm flex flex-col justify-center">
          <div className="font-inter text-label-md text-on-secondary-container flex items-center gap-2">
            <Icon name="volunteer_activism" className="text-lg" /> Propinas
          </div>
          <div className="font-montserrat text-display-lg text-on-secondary-container">
            {formatPrecio(totales.propinas)}
          </div>
          <div className="font-inter text-body-md text-on-secondary-container mt-1">
            Ya incluidas arriba — esto es lo que le corresponde al mesero
          </div>
        </div>
      </div>

      <button
        onClick={handleCerrar}
        disabled={cerrando || totales.cuentas_incluidas === 0}
        className="h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed active:scale-95"
      >
        <Icon name="lock" />
        {cerrando
          ? 'Cerrando...'
          : totales.cuentas_incluidas === 0
          ? 'No hay cuentas nuevas para cerrar'
          : 'CERRAR DÍA'}
      </button>
    </div>
  );
}

export default CuadreCaja;
