import { createContext, useContext, useState, useEffect } from 'react';
import api from '../api/client';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('kanbanmql_token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      // Decode JWT payload to get user info
      try {
        const payload = JSON.parse(atob(token.split('.')[1]));
        const storedUser = localStorage.getItem('kanbanmql_user');
        if (storedUser) {
          setUser(JSON.parse(storedUser));
        } else {
          // Fetch user info from API
          api.get('/auth/me').then(res => {
            setUser(res.data);
            localStorage.setItem('kanbanmql_user', JSON.stringify(res.data));
          }).catch(() => {
            logout();
          });
        }
      } catch (e) {
        logout();
      }
    }
    setLoading(false);
  }, [token]);

  const login = async (email, password) => {
    const response = await api.post('/auth/login', { email, password });
    const data = response.data;
    
    localStorage.setItem('kanbanmql_token', data.access_token);
    setToken(data.access_token);
    
    const userData = {
      id: data.user_id,
      email: email,
      full_name: data.full_name,
      role: data.role,
    };
    localStorage.setItem('kanbanmql_user', JSON.stringify(userData));
    setUser(userData);
    
    return userData;
  };

  const logout = () => {
    localStorage.removeItem('kanbanmql_token');
    localStorage.removeItem('kanbanmql_user');
    setToken(null);
    setUser(null);
  };

  const hasRole = (roles) => {
    if (!user) return false;
    return roles.includes(user.role);
  };

  const value = {
    user,
    token,
    loading,
    isAuthenticated: !!token && !!user,
    login,
    logout,
    hasRole,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

export default AuthContext;
