import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { api, ApiError, onUnauthorized } from '../api/client';
import type { Role, RoleOut } from '../api/types';
import { initSyncEngine } from '../offline/sync';

interface AuthContextValue {
  role: Role | null;
  loading: boolean;
  login: (pin: string) => Promise<Role>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

const CACHED_ROLE_KEY = 'prep_cached_role';

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [role, setRole] = useState<Role | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    initSyncEngine();
    const unsubscribe = onUnauthorized(() => {
      setRole(null);
      try {
        sessionStorage.removeItem(CACHED_ROLE_KEY);
      } catch {
        // ignore
      }
    });
    return unsubscribe;
  }, []);

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const res = await api<RoleOut>('/auth/me');
        if (!active) return;
        setRole(res.role);
        try {
          sessionStorage.setItem(CACHED_ROLE_KEY, res.role);
        } catch {
          // ignore
        }
      } catch (err) {
        if (!active) return;
        if (err instanceof ApiError && err.status === 401) {
          setRole(null);
        } else if (!navigator.onLine) {
          // Offline grace: restore session role if previously authenticated in this tab
          try {
            const cached = sessionStorage.getItem(CACHED_ROLE_KEY) as Role | null;
            if (cached === 'learner' || cached === 'admin') {
              setRole(cached);
            }
          } catch {
            // ignore
          }
        }
      } finally {
        if (active) setLoading(false);
      }
    })();

    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (pin: string): Promise<Role> => {
    const res = await api<RoleOut>('/auth/login', {
      method: 'POST',
      body: { pin },
    });
    setRole(res.role);
    try {
      sessionStorage.setItem(CACHED_ROLE_KEY, res.role);
    } catch {
      // ignore
    }
    return res.role;
  }, []);

  const logout = useCallback(async (): Promise<void> => {
    try {
      await api<{ ok: boolean }>('/auth/logout', { method: 'POST' });
    } catch {
      // clear local state even if offline
    } finally {
      setRole(null);
      try {
        sessionStorage.removeItem(CACHED_ROLE_KEY);
      } catch {
        // ignore
      }
    }
  }, []);

  return (
    <AuthContext.Provider value={{ role, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used inside AuthProvider');
  }
  return ctx;
}

export function RequireAuth({ children }: { children: React.ReactNode }) {
  const { role, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-cream-100 dark:bg-stone-950">
        <div className="flex flex-col items-center gap-3 text-stone-500 dark:text-stone-400">
          <div className="w-8 h-8 rounded-full border-2 border-teal-700 border-t-transparent animate-spin" />
          <p className="text-sm font-medium">Loading workspace…</p>
        </div>
      </div>
    );
  }

  if (!role) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <>{children}</>;
}

export function RequireAdmin({ children }: { children: React.ReactNode }) {
  const { role, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-cream-100 dark:bg-stone-950">
        <div className="w-8 h-8 rounded-full border-2 border-teal-700 border-t-transparent animate-spin" />
      </div>
    );
  }

  if (!role) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (role !== 'admin') {
    return <Navigate to="/" replace />;
  }

  return <>{children}</>;
}
