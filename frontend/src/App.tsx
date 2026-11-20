import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider, useAuth } from './context/AuthContext';
import { AppLayout } from './components/layout/AppLayout';
import { Login } from './pages/Login';
import { Dashboard } from './pages/Dashboard';
import { RfqList } from './pages/RfqList';
import { RfqCreate } from './pages/RfqCreate';
import { RfqDetail } from './pages/RfqDetail';
import { QuotationList } from './pages/QuotationList';
import { QuotationDetail } from './pages/QuotationDetail';
import { ProductCatalog } from './pages/ProductCatalog';
import { CustomerList } from './pages/CustomerList';
import { FollowUps } from './pages/FollowUps';
import { Analytics } from './pages/Analytics';
import { Settings } from './pages/Settings';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-[#F7F7F4] flex items-center justify-center text-xs text-[#171717]/60">
        Authenticating...
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
};

export const App: React.FC = () => {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<Login />} />

            <Route
              path="/"
              element={
                <ProtectedRoute>
                  <AppLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<Navigate to="/dashboard" replace />} />
              <Route path="dashboard" element={<Dashboard />} />
              <Route path="rfqs" element={<RfqList />} />
              <Route path="rfqs/new" element={<RfqCreate />} />
              <Route path="rfqs/:id" element={<RfqDetail />} />
              <Route path="quotations" element={<QuotationList />} />
              <Route path="quotations/:id" element={<QuotationDetail />} />
              <Route path="products" element={<ProductCatalog />} />
              <Route path="customers" element={<CustomerList />} />
              <Route path="follow-ups" element={<FollowUps />} />
              <Route path="analytics" element={<Analytics />} />
              <Route path="settings" element={<Settings />} />
            </Route>

            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  );
};

export default App;
