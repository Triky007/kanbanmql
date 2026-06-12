import { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Layout.css';

const ROLE_LABELS = {
  admin: 'Administrador',
  direccion: 'Dirección',
  tecnico: 'Técnico',
  cliente: 'Cliente',
  operario: 'Operario',
};

const NAV_ITEMS = [
  { path: '/', label: 'Dashboard', icon: '📊', roles: null },
  { path: '/projects', label: 'Proyectos', icon: '📁', roles: null },
  { path: '/machines', label: 'Máquinas', icon: '⚙️', roles: null },
  { path: '/courses', label: 'Formaciones', icon: '📚', roles: null },
  { path: '/exams', label: 'Exámenes', icon: '📝', roles: null },
  { path: '/maintenance', label: 'Mantenimientos', icon: '🔧', roles: ['admin', 'direccion', 'tecnico'] },
  { path: '/admin', label: 'Administración', icon: '🛡️', roles: ['admin'] },
];

export default function Layout() {
  const [collapsed, setCollapsed] = useState(false);
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const filteredNav = NAV_ITEMS.filter(item => {
    if (!item.roles) return true;
    return item.roles.includes(user?.role);
  });

  return (
    <div className={`layout ${collapsed ? 'layout-collapsed' : ''}`}>
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="sidebar-logo">
            <svg width="32" height="32" viewBox="0 0 40 40" fill="none">
              <rect width="40" height="40" rx="10" fill="url(#sidebar-logo-grad)"/>
              <path d="M10 13h6v14h-6zM17 10h6v17h-6zM24 16h6v11h-6z" fill="white" opacity="0.9"/>
              <defs>
                <linearGradient id="sidebar-logo-grad" x1="0" y1="0" x2="40" y2="40">
                  <stop stopColor="hsl(200, 85%, 50%)"/>
                  <stop offset="1" stopColor="hsl(170, 70%, 45%)"/>
                </linearGradient>
              </defs>
            </svg>
            {!collapsed && <span className="sidebar-brand">KanbanMQL</span>}
          </div>
          <button
            className="sidebar-toggle"
            onClick={() => setCollapsed(!collapsed)}
            title={collapsed ? 'Expandir' : 'Colapsar'}
          >
            {collapsed ? '→' : '←'}
          </button>
        </div>

        <nav className="sidebar-nav">
          {filteredNav.map(item => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === '/'}
              className={({ isActive }) => `sidebar-link ${isActive ? 'sidebar-link-active' : ''}`}
              title={item.label}
            >
              <span className="sidebar-icon">{item.icon}</span>
              {!collapsed && <span className="sidebar-label">{item.label}</span>}
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div className="sidebar-user" title={user?.email}>
            <div className="sidebar-avatar">
              {user?.full_name?.charAt(0).toUpperCase()}
            </div>
            {!collapsed && (
              <div className="sidebar-user-info">
                <div className="sidebar-user-name">{user?.full_name}</div>
                <span className={`badge badge-role-${user?.role}`}>
                  {ROLE_LABELS[user?.role] || user?.role}
                </span>
              </div>
            )}
          </div>
          <button className="sidebar-logout" onClick={handleLogout} title="Cerrar sesión">
            {collapsed ? '🚪' : '🚪 Salir'}
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}
