import { useNavigate } from 'react-router-dom';
import { usePedidos } from '../../hooks/usePedidos';
import { useToast } from '../Common/Toast';
import { useAuth } from '../../hooks/useAuth';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { TicketList } from './TicketList';

export function KitchenScreen() {
  const { pedidos, loading, marcarEnProceso, marcarEntregado } = usePedidos([
    'espera',
    'en_proceso',
    'devuelto',
  ]);
  const { addToast } = useToast();
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const handleEnProceso = async (pedidoId) => {
    try {
      await marcarEnProceso(pedidoId);
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al actualizar pedido', 'error');
    }
  };

  const handleEntregado = async (pedidoId) => {
    try {
      await marcarEntregado(pedidoId);
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al actualizar pedido', 'error');
    }
  };

  return (
    <div className="bg-on-surface text-inverse-on-surface font-inter h-screen overflow-hidden flex flex-col">
      <header className="bg-on-surface w-full h-16 shrink-0 border-b border-outline shadow-sm flex justify-between items-center px-margin-desktop">
        <h1 className="font-montserrat text-headline-md font-bold text-primary-fixed-dim">
          Vamos pa' que coco
        </h1>
        <div className="flex items-center gap-4">
          <span className="hidden md:block font-inter text-label-md text-primary-fixed opacity-80">
            {user?.nombre}
          </span>
          <button
            onClick={handleLogout}
            className="flex items-center gap-2 px-3 py-1.5 bg-error text-on-error rounded-lg hover:opacity-90 transition-colors border-none cursor-pointer"
          >
            <Icon name="logout" className="text-[20px]" />
            <span className="hidden md:block font-inter text-label-md">Salir</span>
          </button>
        </div>
      </header>

      {loading ? <Loading texto="Cargando pedidos..." /> : (
        <TicketList
          pedidos={pedidos}
          onEnProceso={handleEnProceso}
          onEntregado={handleEntregado}
        />
      )}
    </div>
  );
}

export default KitchenScreen;
