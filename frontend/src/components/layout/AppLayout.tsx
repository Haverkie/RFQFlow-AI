import React, { useState } from 'react';
import { Outlet, NavLink, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  FileSpreadsheet,
  FileText,
  Boxes,
  Users,
  Clock,
  BarChart3,
  Settings,
  LogOut,
  ChevronLeft,
  ChevronRight,
  PlusCircle,
  Cpu
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

export const AppLayout: React.FC = () => {
  const { user, logout, isAdmin } = useAuth();
  const [collapsed, setCollapsed] = useState(false);
  const location = useLocation();

  const navItems = [
    { label: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
    { label: 'RFQs', path: '/rfqs', icon: FileSpreadsheet },
    { label: 'Quotations', path: '/quotations', icon: FileText },
    { label: 'Product Catalogue', path: '/products', icon: Boxes },
    { label: 'Customers', path: '/customers', icon: Users },
    { label: 'Follow-ups', path: '/follow-ups', icon: Clock },
    { label: 'Analytics', path: '/analytics', icon: BarChart3 },
    { label: 'Settings', path: '/settings', icon: Settings },
  ];

  return (
    <div className="flex h-screen bg-[#F7F7F4] text-[#171717] font-sans overflow-hidden">
      {/* Sidebar: Secondary #171717 charcoal */}
      <aside
        className={`flex flex-col bg-[#171717] text-[#F7F7F4] transition-all duration-200 border-r border-[#171717]/20 z-20 ${
          collapsed ? 'w-16' : 'w-64'
        }`}
      >
        {/* Brand Header */}
        <div className="flex items-center justify-between px-4 h-16 border-b border-[#F7F7F4]/10">
          {!collapsed ? (
            <div className="flex items-center space-x-2">
              <div className="w-7 h-7 rounded bg-[#D6FF64] flex items-center justify-center text-[#171717] font-bold text-xs tracking-wider">
                RF
              </div>
              <div>
                <span className="font-semibold tracking-tight text-sm text-[#F7F7F4]">
                  RFQFlow AI
                </span>
                <span className="block text-[10px] text-[#F7F7F4]/60 font-medium leading-none">
                  by Haverkie AI
                </span>
              </div>
            </div>
          ) : (
            <div className="w-8 h-8 rounded bg-[#D6FF64] flex items-center justify-center text-[#171717] font-bold text-xs mx-auto">
              RF
            </div>
          )}
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="p-1 rounded text-[#F7F7F4]/60 hover:text-[#F7F7F4] hover:bg-[#F7F7F4]/10 transition-colors"
            title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
          </button>
        </div>

        {/* Quick Action: New RFQ */}
        <div className="p-3">
          <NavLink
            to="/rfqs/new"
            className={`flex items-center justify-center py-2.5 px-3 rounded-md text-xs font-semibold bg-[#D6FF64] text-[#171717] hover:bg-[#D6FF64]/90 transition-all ${
              collapsed ? 'px-0' : ''
            }`}
            title="Create New RFQ"
          >
            <PlusCircle size={15} className={collapsed ? '' : 'mr-2'} />
            {!collapsed && <span>New RFQ</span>}
          </NavLink>
        </div>

        {/* Navigation items */}
        <nav className="flex-1 px-2 py-2 space-y-1 overflow-y-auto">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname.startsWith(item.path);
            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={`flex items-center px-3 py-2 rounded-md text-xs font-medium transition-colors ${
                  isActive
                    ? 'bg-[#F7F7F4]/15 text-[#D6FF64]'
                    : 'text-[#F7F7F4]/75 hover:bg-[#F7F7F4]/10 hover:text-[#F7F7F4]'
                }`}
                title={item.label}
              >
                <Icon size={16} className={collapsed ? 'mx-auto' : 'mr-3'} />
                {!collapsed && <span>{item.label}</span>}
              </NavLink>
            );
          })}
        </nav>

        {/* User & Sign Out Footer */}
        <div className="p-3 border-t border-[#F7F7F4]/10">
          {!collapsed ? (
            <div className="flex items-center justify-between">
              <div className="overflow-hidden pr-2">
                <div className="text-xs font-medium text-[#F7F7F4] truncate">
                  {user?.full_name || 'Vikramaditya Rao'}
                </div>
                <div className="text-[10px] text-[#F7F7F4]/50 flex items-center gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-[#D6FF64]"></span>
                  {isAdmin ? 'Admin' : 'Sales Engineer'}
                </div>
              </div>
              <button
                onClick={logout}
                className="p-1.5 rounded text-[#F7F7F4]/60 hover:text-[#F7F7F4] hover:bg-[#F7F7F4]/10 transition-colors"
                title="Sign out"
              >
                <LogOut size={16} />
              </button>
            </div>
          ) : (
            <button
              onClick={logout}
              className="w-full flex justify-center p-2 rounded text-[#F7F7F4]/60 hover:text-[#F7F7F4] hover:bg-[#F7F7F4]/10 transition-colors"
              title="Sign out"
            >
              <LogOut size={16} />
            </button>
          )}
        </div>
      </aside>

      {/* Main Content Workspace: Primary #F7F7F4 */}
      <div className="flex-1 flex flex-col h-screen overflow-hidden">
        {/* Top bar */}
        <header className="h-16 bg-[#F7F7F4] border-b border-[#171717]/10 px-8 flex items-center justify-between flex-shrink-0">
          <div className="flex items-center space-x-3">
            <span className="text-xs font-semibold uppercase tracking-wider text-[#171717]/60">
              Haverkie Industrial AI Systems
            </span>
            <span className="text-[#171717]/30">•</span>
            <span className="text-xs text-[#171717]/80 flex items-center gap-1.5">
              <Cpu size={13} className="text-[#171717]" />
              Gemini Powered Extraction Engine
            </span>
          </div>

          <div className="flex items-center space-x-4">
            <div className="text-xs px-2.5 py-1 rounded bg-[#171717]/5 border border-[#171717]/10 text-[#171717]/80">
              GSTIN: <span className="font-mono font-medium">27AABCU9603R1ZM</span>
            </div>
          </div>
        </header>

        {/* Scrollable Page Body */}
        <main className="flex-1 overflow-y-auto p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
