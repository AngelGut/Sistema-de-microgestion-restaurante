import { NavLink } from 'react-router-dom';
import { Icon } from '../Common/Icon';

export function SidebarNavItem({ to, label, icon, end, collapsed, onClick }) {
  return (
    <NavLink
      to={to}
      end={end}
      onClick={onClick}
      title={collapsed ? label : undefined}
      className={({ isActive }) =>
        `flex items-center gap-3 rounded-xl px-4 py-3 mx-2 font-inter text-label-md transition-colors ${
          collapsed ? 'justify-center px-0' : ''
        } ${
          isActive
            ? 'bg-secondary-container text-on-secondary-container'
            : 'text-on-surface-variant hover:bg-surface-container-high'
        }`
      }
    >
      <Icon name={icon} filled={false} />
      {!collapsed && label}
    </NavLink>
  );
}

export default SidebarNavItem;
