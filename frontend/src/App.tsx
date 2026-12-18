import { Navigate, Outlet, Route, Routes } from 'react-router-dom';
import { RequireAdmin, RequireAuth } from './auth/AuthContext';
import { AppShell } from './components/AppShell';
import { AdminPage } from './pages/AdminPage';
import { CardsPage } from './pages/CardsPage';
import { GuidePage } from './pages/GuidePage';
import { LoginPage } from './pages/LoginPage';
import { PyqsPage } from './pages/PyqsPage';
import { ResourcesPage } from './pages/ResourcesPage';
import { StatsPage } from './pages/StatsPage';
import { TodayPage } from './pages/TodayPage';

function AuthenticatedLayout() {
  return (
    <RequireAuth>
      <AppShell>
        <Outlet />
      </AppShell>
    </RequireAuth>
  );
}

export function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<AuthenticatedLayout />}>
        <Route path="/" element={<TodayPage />} />
        <Route path="/cards" element={<CardsPage />} />
        <Route path="/pyqs" element={<PyqsPage />} />
        <Route path="/pyqs/mock" element={<PyqsPage />} />
        <Route path="/resources" element={<ResourcesPage />} />
        <Route path="/guide" element={<GuidePage />} />
        <Route path="/stats" element={<StatsPage />} />
        <Route
          path="/admin"
          element={
            <RequireAdmin>
              <AdminPage />
            </RequireAdmin>
          }
        />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;
