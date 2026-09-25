import { Icon } from '../Common/Icon';

export function StateButtons({ estado, onEnProceso, onEntregado }) {
  if (estado === 'espera' || estado === 'devuelto') {
    return (
      <div className="p-3 2xl:p-5 border-t border-outline flex gap-2 2xl:gap-3">
        <button
          onClick={onEnProceso}
          className="flex-1 bg-secondary-container text-on-secondary-container h-touch-target 2xl:h-16 rounded-lg font-inter text-label-xl 2xl:text-headline-md hover:opacity-90 active:scale-95 transition-all"
        >
          En Proceso
        </button>
        {estado === 'devuelto' && (
          <button
            onClick={onEntregado}
            className="flex-1 bg-[#10b981] text-white h-touch-target 2xl:h-16 rounded-lg font-inter text-label-xl 2xl:text-headline-md hover:opacity-90 active:scale-95 transition-all flex items-center justify-center gap-1"
          >
            <Icon name="check_circle" filled />
            LISTO
          </button>
        )}
      </div>
    );
  }

  if (estado === 'en_proceso') {
    return (
      <div className="p-3 2xl:p-5 border-t border-outline">
        <button
          onClick={onEntregado}
          className="w-full bg-[#10b981] text-white h-touch-target 2xl:h-16 rounded-lg font-inter text-label-xl 2xl:text-headline-md hover:opacity-90 active:scale-95 transition-all flex items-center justify-center gap-2"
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
