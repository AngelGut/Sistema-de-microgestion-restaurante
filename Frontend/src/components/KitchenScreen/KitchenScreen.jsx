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
      <header className="bg-on-surface w-full h-16 2xl:h-20 shrink-0 border-b border-outline shadow-sm flex justify-between items-center gap-3 px-3 sm:px-6 lg:px-8 2xl:px-12">
        <h1 className="min-w-0 truncate font-montserrat text-headline-md 2xl:text-headline-lg font-bold text-primary-fixed-dim">
          Vamos pa' que coco
        </h1>
        <div className="flex shrink-0 items-center gap-2 2xl:gap-4">
          <span className="hidden md:block font-inter text-label-md 2xl:text-body-md text-primary-fixed opacity-80">
            {user?.nombre}
          </span>
          <button
            onClick={handleLogout}
            className="flex items-center gap-2 px-3 py-1.5 2xl:px-5 2xl:py-2.5 bg-error text-on-error rounded-lg hover:opacity-90 transition-colors border-none cursor-pointer"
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
