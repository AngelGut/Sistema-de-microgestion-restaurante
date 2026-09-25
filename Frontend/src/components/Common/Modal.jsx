import { Icon } from './Icon';

export function Modal({ isOpen, onClose, title, children, footer }) {
  if (!isOpen) return null;

  return (
    <div
      onClick={onClose}
      className="fixed inset-0 z-[1000] bg-on-background/50 backdrop-blur-sm flex items-center justify-center p-4"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="bg-surface-container-lowest rounded-xl shadow-2xl w-full max-w-md max-h-[calc(100dvh-2rem)] flex flex-col"
      >
        <div className="flex justify-between items-center gap-3 px-4 sm:px-6 py-4 border-b border-outline-variant">
          <h2 className="min-w-0 break-words font-montserrat text-headline-md text-primary m-0">{title}</h2>
          <button
            onClick={onClose}
            aria-label="Cerrar"
            className="text-on-surface-variant hover:text-on-surface bg-transparent border-none cursor-pointer"
          >
            <Icon name="close" />
          </button>
        </div>

        <div className="p-4 sm:p-6 overflow-y-auto">{children}</div>

        {footer && (
          <div className="px-4 sm:px-6 py-4 border-t border-outline-variant flex justify-end gap-2">
            {footer}
          </div>
        )}
      </div>
    </div>
  );
}

export default Modal;
