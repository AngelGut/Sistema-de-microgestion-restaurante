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

  return (
    <main className="flex-1 bg-on-surface p-4 overflow-x-auto flex gap-4 h-full">
      {pedidos.map((pedido) => (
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
