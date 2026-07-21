import { TimerDisplay } from './TimerDisplay';
import { StateButtons } from './StateButtons';
import { Icon } from '../Common/Icon';
import { separarEspecificaciones } from '../../utils/formatters';

const HEADER_TINTS = {
  espera: 'bg-[#fed023]/10',
  en_proceso: 'bg-[#c64f00]/10',
};

export function TicketCard({ pedido, onEnProceso, onEntregado }) {
  const { ingredientes, adicionales } = separarEspecificaciones(pedido.especificaciones);
  const editado = !!pedido.editado_en;

  return (
    <div
      className={`bg-inverse-surface rounded-xl shadow-[0_4px_12px_rgba(0,0,0,0.5)] w-[320px] shrink-0 flex flex-col border-x border-b ${
        editado ? 'border-2 border-[#f59e0b] animate-pulse' : 'border-outline'
      }`}
    >
      {editado && (
        <div className="px-3 py-1.5 bg-[#f59e0b] text-[#1a1300] font-inter text-label-md font-bold flex items-center gap-1 rounded-t-xl">
          <Icon name="warning" className="text-[18px]" /> PEDIDO EDITADO — revisar cambios
        </div>
      )}
      <div className={`p-3 border-b border-outline flex flex-col gap-1 ${HEADER_TINTS[pedido.estado] || ''}`}>
        <div className="flex justify-between items-center">
          <div className="font-montserrat text-headline-md text-secondary-fixed">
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

      <div className="p-4 flex-1 overflow-y-auto space-y-4">
        <div>
          <div className="font-inter text-ticket-item-lg text-inverse-on-surface">
            {pedido.cantidad}x {pedido.producto}
          </div>
          {(ingredientes.length > 0 || adicionales.length > 0) && (
            <ul className="pl-4 mt-1 font-inter text-body-lg">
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
