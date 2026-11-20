import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { api } from '../api/client';
import { ArrowRight, ShieldCheck, KeyRound } from 'lucide-react';

export const Login: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      const response = await api.login({ email, password });
      login(response.access_token, {
        id: response.user_id,
        organization_id: response.organization_id,
        email: response.email,
        full_name: response.full_name,
        role: response.role,
        is_active: true,
        created_at: new Date().toISOString(),
      });
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.message || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  const fillCredentials = (userType: 'admin' | 'sales') => {
    if (userType === 'admin') {
      setEmail('admin@haverkie.ai');
      setPassword('Admin@123456');
    } else {
      setEmail('sales@haverkie.ai');
      setPassword('Sales@123456');
    }
  };

  return (
    <div className="min-h-screen bg-[#F7F7F4] flex flex-col justify-center py-12 px-6 lg:px-8">
      <div className="sm:mx-auto sm:w-full sm:max-w-md text-center">
        <div className="w-12 h-12 rounded-lg bg-[#171717] text-[#D6FF64] flex items-center justify-center font-bold text-lg mx-auto mb-4 border border-[#171717]">
          RF
        </div>
        <h2 className="text-2xl font-bold tracking-tight text-[#171717]">
          RFQFlow AI
        </h2>
        <p className="mt-1 text-xs text-[#171717]/60">
          Developed by Haverkie AI • Industrial Quotation Automation
        </p>
      </div>

      <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md">
        <div className="bg-[#FFFFFF] py-8 px-6 border border-[#171717]/15 rounded-lg shadow-sm sm:px-10">
          {error && (
            <div className="mb-5 p-3 rounded bg-red-50 border border-red-200 text-xs text-red-700">
              {error}
            </div>
          )}

          <form className="space-y-4" onSubmit={handleSubmit}>
            <div>
              <label className="block text-xs font-medium text-[#171717]">
                Corporate Email Address
              </label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="mt-1.5 block w-full px-3 py-2 text-xs bg-[#F7F7F4] border border-[#171717]/20 rounded focus:border-[#171717] focus:ring-1 focus:ring-[#171717] outline-none transition-colors"
                placeholder="name@company.com"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-[#171717]">
                Password
              </label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="mt-1.5 block w-full px-3 py-2 text-xs bg-[#F7F7F4] border border-[#171717]/20 rounded focus:border-[#171717] focus:ring-1 focus:ring-[#171717] outline-none transition-colors"
                placeholder="••••••••"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full flex items-center justify-center py-2.5 px-4 rounded text-xs font-semibold bg-[#171717] text-[#F7F7F4] hover:bg-[#171717]/90 active:bg-[#171717] transition-colors disabled:opacity-50 mt-2"
            >
              {loading ? 'Authenticating...' : 'Sign In to Workspace'}
              <ArrowRight size={14} className="ml-2 text-[#D6FF64]" />
            </button>
          </form>

          {/* Demonstration Quick Fill */}
          <div className="mt-6 pt-5 border-t border-[#171717]/10">
            <span className="block text-[11px] font-medium text-[#171717]/60 mb-2.5 text-center">
              Demonstration Credentials
            </span>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => fillCredentials('admin')}
                className="py-1.5 px-2 text-[11px] rounded bg-[#F7F7F4] border border-[#171717]/15 text-[#171717] hover:border-[#171717] transition-all flex items-center justify-center gap-1"
              >
                <ShieldCheck size={12} className="text-[#171717]" />
                Admin Role
              </button>
              <button
                type="button"
                onClick={() => fillCredentials('sales')}
                className="py-1.5 px-2 text-[11px] rounded bg-[#F7F7F4] border border-[#171717]/15 text-[#171717] hover:border-[#171717] transition-all flex items-center justify-center gap-1"
              >
                <KeyRound size={12} className="text-[#171717]" />
                Sales Engineer
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
