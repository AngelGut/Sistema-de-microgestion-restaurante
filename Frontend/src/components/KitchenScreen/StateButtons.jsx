import { Icon } from '../Common/Icon';

export function StateButtons({ estado, onEnProceso, onEntregado }) {
  if (estado === 'espera') {
    return (
      <div className="p-3 border-t border-outline">
        <button
          onClick={onEnProceso}
          className="w-full bg-secondary-container text-on-secondary-container h-touch-target rounded-lg font-inter text-label-xl hover:opacity-90 active:scale-95 transition-all"
        >
          En Proceso
        </button>
      </div>
    );
  }

  if (estado === 'en_proceso') {
    return (
      <div className="p-3 border-t border-outline">
        <button
          onClick={onEntregado}
          className="w-full bg-[#10b981] text-white h-touch-target rounded-lg font-inter text-label-xl hover:opacity-90 active:scale-95 transition-all flex items-center justify-center gap-2"
        >
          <Icon name="check_circle" filled />
          LISTO
        </button>
      </div>
    );
  }

  return null;
}

export default StateButtons;
