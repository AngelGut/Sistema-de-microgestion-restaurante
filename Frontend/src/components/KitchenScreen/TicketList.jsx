import { TicketCard } from './TicketCard';

export function TicketList({ pedidos, onEnProceso, onEntregado }) {
  if (pedidos.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <p className="font-inter text-body-lg text-[#10b981] flex items-center gap-2">
          ✓ Sin pedidos pendientes
        </p>
      </div>
    );
  }

  // Ordenar: pedidos con estado 'devuelto' van primero (alta prioridad)
  const pedidosOrdenados = [...pedidos].sort((a, b) => {
    if (a.estado === 'devuelto' && b.estado !== 'devuelto') return -1;
    if (b.estado === 'devuelto' && a.estado !== 'devuelto') return 1;
    return 0;
  });

  return (
    <main className="flex-1 bg-on-surface p-3 sm:p-4 2xl:p-6 overflow-x-auto overflow-y-hidden flex gap-3 sm:gap-4 2xl:gap-6 h-full">
      {pedidosOrdenados.map((pedido) => (
        <TicketCard
          key={pedido.id}
          pedido={pedido}
          onEnProceso={onEnProceso}
          onEntregado={onEntregado}
        />
      ))}
    </main>
  );
}

export default TicketList;
