import { TimerDisplay } from './TimerDisplay';
import { StateButtons } from './StateButtons';
import { Icon } from '../Common/Icon';
import { separarEspecificaciones } from '../../utils/formatters';

const HEADER_TINTS = {
  espera: 'bg-[#fed023]/10',
  en_proceso: 'bg-[#c64f00]/10',
  devuelto: 'bg-[#b3261e]/20',
};

export function TicketCard({ pedido, onEnProceso, onEntregado }) {
  const {
    ingredientes,
    adicionales,
    motivoDevolucion: motivoDesdeEspecificaciones,
  } = separarEspecificaciones(pedido.especificaciones);
  const editado = !!pedido.editado_en;
  const esDevuelto = pedido.estado === 'devuelto';
  const motivoDevolucion = motivoDesdeEspecificaciones;

  return (
    <div
      className={`bg-inverse-surface rounded-xl shadow-[0_4px_12px_rgba(0,0,0,0.5)] w-[min(320px,calc(100vw-1.5rem))] sm:w-[320px] lg:w-[360px] 2xl:w-[min(26vw,480px)] shrink-0 flex flex-col border-x border-b ${
        esDevuelto
          ? 'border-2 border-[#b3261e] ring-2 ring-[#b3261e]/50 animate-pulse'
          : editado
          ? 'border-2 border-[#f59e0b] animate-pulse'
          : 'border-outline'
      }`}
    >
      {esDevuelto && (
        <div className="px-3 2xl:px-4 py-1.5 2xl:py-2 bg-[#b3261e] text-white font-inter text-label-md 2xl:text-body-md font-extrabold flex items-center gap-1 rounded-t-xl tracking-wide uppercase">
          <Icon name="priority_high" className="text-[18px]" /> ALTA PRIORIDAD — DEVUELTO
        </div>
      )}
      {!esDevuelto && editado && (
        <div className="px-3 2xl:px-4 py-1.5 2xl:py-2 bg-[#f59e0b] text-[#1a1300] font-inter text-label-md 2xl:text-body-md font-bold flex items-center gap-1 rounded-t-xl">
          <Icon name="warning" className="text-[18px]" /> PEDIDO EDITADO — revisar cambios
        </div>
      )}
      <div className={`p-3 2xl:p-5 border-b border-outline flex flex-col gap-1 ${HEADER_TINTS[pedido.estado] || ''}`}>
        <div className="flex justify-between items-center">
          <div className="font-montserrat text-headline-md 2xl:text-headline-lg text-secondary-fixed">
            Mesa {pedido.mesa}
          </div>
          <div className="font-inter text-label-md text-surface-variant">#{pedido.id}</div>
        </div>
        <div className="flex justify-between items-center">
          <div className="font-inter text-label-md text-inverse-on-surface opacity-90">
            {pedido.cuenta}
          </div>
          <TimerDisplay createdAt={pedido.created_at} />
        </div>
      </div>

      <div className="p-4 2xl:p-6 flex-1 overflow-y-auto space-y-4 2xl:space-y-6">
        {esDevuelto && motivoDevolucion && (
          <div className="p-2.5 rounded-lg bg-[#b3261e]/25 border border-[#b3261e]/60 text-[#ffb4ab] font-inter text-body-sm flex flex-col gap-1">
            <span className="font-bold flex items-center gap-1 text-white">
              <Icon name="assignment_late" className="text-[16px] text-[#ffb4ab]" /> Motivo de devolución:
            </span>
            <span>"{motivoDevolucion}"</span>
          </div>
        )}

        <div>
          <div className="font-inter text-ticket-item-lg 2xl:text-[32px] 2xl:leading-10 text-inverse-on-surface break-words">
            {pedido.cantidad}x {pedido.producto}
          </div>
          {(ingredientes.length > 0 || adicionales.length > 0) && (
            <ul className="pl-4 mt-1 font-inter text-body-lg 2xl:text-[20px] 2xl:leading-8">
              {ingredientes.map((nombre) => (
                <li key={nombre} className="text-[#ef4444]">
                  − {nombre}
                </li>
              ))}
              {adicionales.map((nombre) => (
                <li key={nombre} className="text-[#10b981]">
                  + {nombre}
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <StateButtons
        estado={pedido.estado}
        onEnProceso={() => onEnProceso(pedido.id)}
        onEntregado={() => onEntregado(pedido.id)}
      />
    </div>
  );
}

export default TicketCard;
