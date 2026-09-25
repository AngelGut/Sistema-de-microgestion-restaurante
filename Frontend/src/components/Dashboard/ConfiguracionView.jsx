import { useAuth } from '../../hooks/useAuth';
import { Icon } from '../Common/Icon';
import { formatRol } from '../../utils/formatters';

function Fila({ label, valor, icon }) {
  return (
    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 py-4 border-b border-outline-variant last:border-0">
      <span className="font-inter text-body-md text-on-surface-variant flex items-center gap-2">
        <Icon name={icon} className="text-lg" />
        {label}
      </span>
      <span className="font-inter text-body-md font-semibold text-on-surface break-words">{valor}</span>
    </div>
  );
}

export function ConfiguracionView() {
  const { user, role } = useAuth();

  return (
    <div className="flex flex-col gap-6 max-w-lg">
      <h1 className="font-montserrat text-display-lg text-on-surface">Ajustes</h1>

      <div className="bg-surface-container-lowest border border-outline-variant rounded-xl p-6 shadow-sm">
        <Fila label="Nombre" valor={user?.nombre} icon="badge" />
        <Fila label="Usuario" valor={user?.username} icon="account_circle" />
        <Fila label="Rol" valor={formatRol(role)} icon="verified_user" />
        <Fila label="Aplicación" valor="Vamos Pa' Que Coco" icon="restaurant" />
      </div>
    </div>
  );
}

export default ConfiguracionView;
