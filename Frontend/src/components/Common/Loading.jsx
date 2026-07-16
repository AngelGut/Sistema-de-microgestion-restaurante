export function Loading({ texto = 'Cargando...' }) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 p-12 text-on-surface-variant">
      <div className="w-8 h-8 rounded-full border-4 border-surface-variant border-t-primary animate-spin" />
      <span className="font-inter text-body-md">{texto}</span>
    </div>
  );
}

export default Loading;
