import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function ProtectedRoute({ children, roles }) {
  const { isAuthenticated, user, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex items-center justify-center" style={{ height: '100vh' }}>
        <div className="skeleton" style={{ width: 40, height: 40, borderRadius: '50%' }} />
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (roles && !roles.includes(user?.role)) {
    return (
      <div className="flex flex-col items-center justify-center" style={{ height: '100vh', gap: 'var(--space-4)' }}>
        <div style={{ fontSize: '4rem', opacity: 0.3 }}>🔒</div>
        <h2>Sin permisos</h2>
        <p className="text-secondary">No tienes acceso a esta sección</p>
      </div>
    );
  }

  return children;
}
