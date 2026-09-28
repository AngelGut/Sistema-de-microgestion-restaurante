import { useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth';
import { useSidebarCollapsed } from '../../hooks/useSidebarCollapsed';
import { Icon } from '../Common/Icon';
import { SidebarNavItem } from './SidebarNavItem';

const NAV_ITEMS = [{ to: '/tablet', label: 'Mesas', icon: 'table_restaurant', end: true }];

export function TabletLayout({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [collapsed, toggleCollapsed] = useSidebarCollapsed();
  const isMesasRoute = location.pathname === '/tablet' || location.pathname === '/tablet/';

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="bg-background text-on-background h-screen overflow-hidden flex flex-col antialiased">
      <header className="w-full h-16 shrink-0 bg-surface border-b border-outline-variant shadow-sm flex justify-between items-center px-3 sm:px-margin-tablet">
        <div className="flex items-center gap-3 min-w-0">
          <button
            onClick={() => navigate(-1)}
            aria-label="Volver"
            className="w-10 h-10 shrink-0 flex items-center justify-center rounded-full hover:bg-surface-container-highest transition-colors text-on-surface-variant bg-transparent border-none cursor-pointer"
          >
            <Icon name="arrow_back" />
          </button>
          <h1 className="font-montserrat text-headline-md font-bold text-primary truncate">
            Vamos pa' que coco
          </h1>
        </div>
        <div className="flex shrink-0 items-center gap-1 sm:gap-4">
          <button
            type="button"
            onClick={() => navigate('/tablet')}
            aria-label="Ir a mesas"
            aria-current={isMesasRoute ? 'page' : undefined}
            title="Mesas"
            className={`h-touch-target min-w-touch-target px-3 flex items-center justify-center gap-2 rounded-full transition-colors border-none cursor-pointer active:scale-95 ${
              isMesasRoute
                ? 'bg-secondary-container text-on-secondary-container'
                : 'bg-transparent text-on-surface-variant hover:bg-surface-container-highest hover:text-primary'
            }`}
          >
            <Icon name="table_restaurant" />
            <span className="hidden sm:inline font-inter text-label-md">Mesas</span>
          </button>
          <div className="hidden sm:flex flex-col items-end mr-2">
            <span className="font-inter text-body-md font-semibold text-on-surface">
              {user?.nombre}
            </span>
            <span className="font-inter text-label-md text-primary flex items-center gap-1">
              <span className="w-2 h-2 rounded-full bg-green-500 inline-block" /> Conectado
            </span>
          </div>
          <button
            onClick={handleLogout}
            aria-label="Cerrar sesión"
            className="p-2 text-on-surface-variant hover:text-primary transition-colors h-touch-target w-touch-target flex items-center justify-center rounded-full active:scale-95 bg-transparent border-none cursor-pointer"
          >
            <Icon name="logout" />
          </button>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        <aside
          className={`bg-surface-container-low border-r border-outline-variant shadow-sm hidden md:flex flex-col py-6 h-full shrink-0 transition-all ${
            collapsed ? 'w-20' : 'w-64'
          }`}
        >
          <nav className="flex-1 flex flex-col gap-2 px-2">
            {NAV_ITEMS.map((item) => (
              <SidebarNavItem key={item.to} {...item} collapsed={collapsed} />
            ))}
          </nav>
          <div className="px-2 pt-2 mt-2 border-t border-outline-variant">
            <button
              onClick={toggleCollapsed}
              aria-label={collapsed ? 'Expandir menú' : 'Contraer menú'}
              className="flex items-center justify-center w-full text-on-surface-variant px-4 py-3 hover:bg-surface-container-high transition-colors rounded-xl bg-transparent border-none cursor-pointer"
            >
              <Icon name={collapsed ? 'chevron_right' : 'chevron_left'} />
            </button>
          </div>
        </aside>

        <main className="flex-1 flex flex-col md:flex-row overflow-y-auto md:overflow-hidden bg-surface-container-lowest">
          {children}
        </main>
      </div>
    </div>
  );
}

export default TabletLayout;
