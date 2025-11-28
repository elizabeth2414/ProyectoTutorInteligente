import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from "@/context/AuthContext";
import { ROUTES } from '../../utils/constants';
import Loading from './Loading';

/**
 * Componente para proteger rutas que requieren autenticación
 */
const ProtectedRoute = ({ children, allowedRoles = [] }) => {
  const { isAuthenticated, loading, user, hasRole } = useAuth();
  const location = useLocation();

  // Mostrar loading mientras verifica autenticación
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loading />
      </div>
    );
  }

  // Si no está autenticado, redirigir a login
  if (!isAuthenticated) {
    return <Navigate to={ROUTES.LOGIN} state={{ from: location }} replace />;
  }

  // Si se especifican roles permitidos, verificar
  if (allowedRoles.length > 0) {
    const hasPermission = allowedRoles.some(role => hasRole(role));
    
    if (!hasPermission) {
      return <Navigate to={ROUTES.UNAUTHORIZED} replace />;
    }
  }

  // Usuario autenticado y con permisos
  return children;
};

export default ProtectedRoute;