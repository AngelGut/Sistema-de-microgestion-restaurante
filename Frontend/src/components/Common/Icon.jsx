/**
 * Wrapper sobre Material Symbols Outlined.
 * name: nombre del ícono de Google (ej. "person", "lock", "close").
 * filled: usa la variante rellena (para estados activos/seleccionados).
 */
export function Icon({ name, filled = false, className = '', style, ...props }) {
  return (
    <span
      className={`material-symbols-outlined select-none ${className}`}
      style={{
        fontVariationSettings: filled ? "'FILL' 1" : "'FILL' 0",
        ...style,
      }}
      aria-hidden="true"
      {...props}
    >
      {name}
    </span>
  );
}

export default Icon;
