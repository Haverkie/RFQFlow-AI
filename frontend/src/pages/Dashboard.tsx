import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  FileSpreadsheet,
  FileText,
  Clock,
  CheckCircle2,
  Send,
  AlertCircle,
  PlusCircle,
  Boxes,
  TrendingUp,
  Activity,
  ArrowUpRight
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid
} from 'recharts';
import { api } from '../api/client';
import { DashboardMetrics } from '../types';

export const Dashboard: React.FC = () => {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [daysFilter, setDaysFilter] = useState<number | undefined>(undefined);

  useEffect(() => {
    fetchMetrics();
  }, [daysFilter]);

  const fetchMetrics = async () => {
    setLoading(true);
    try {
      const data = await api.getDashboardMetrics(daysFilter);
      setMetrics(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading && !metrics) {
    return (
      <div className="flex items-center justify-center h-64 text-xs text-[#171717]/60">
        Loading real-time enterprise metrics...
      </div>
    );
  }

  const cards = [
    {
      title: 'Total RFQs Ingested',
      value: metrics?.total_rfqs ?? 0,
      sub: `${metrics?.rfqs_awaiting_review ?? 0} awaiting review`,
      icon: FileSpreadsheet,
      link: '/rfqs',
    },
    {
      title: 'Quotations Pending Approval',
      value: metrics?.quotations_pending_approval ?? 0,
      sub: `${metrics?.draft_quotations ?? 0} in draft status`,
      icon: Clock,
      highlight: (metrics?.quotations_pending_approval ?? 0) > 0,
      link: '/quotations?status=pending_approval',
    },
    {
      title: 'Quotations Delivered',
      value: metrics?.quotations_sent ?? 0,
      sub: `${metrics?.accepted_quotations ?? 0} accepted by clients`,
      icon: Send,
      link: '/quotations?status=sent',
    },
    {
      title: 'Total Quoted Pipeline',
      value: `₹${Number(metrics?.total_quoted_value ?? 0).toLocaleString('en-IN', {
        maximumFractionDigits: 0,
      })}`,
      sub: `Avg cycle: ${metrics?.average_processing_time_hours ?? 0} hrs`,
      icon: TrendingUp,
      link: '/quotations',
    },
  ];

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* Top Banner & Date Filter */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-[#171717]">
            Operations Executive Dashboard
          </h1>
          <p className="text-xs text-[#171717]/60 mt-0.5">
            Verified B2B request for quotation ingestion, technical product matching, and pricing pipeline.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <div className="flex items-center rounded-md border border-[#171717]/15 bg-white p-1 text-xs">
            <button
              onClick={() => setDaysFilter(undefined)}
              className={`px-2.5 py-1 rounded text-xs transition-colors ${
                daysFilter === undefined
                  ? 'bg-[#171717] text-[#F7F7F4] font-medium'
                  : 'text-[#171717]/70 hover:text-[#171717]'
              }`}
            >
              All Time
            </button>
            <button
              onClick={() => setDaysFilter(30)}
              className={`px-2.5 py-1 rounded text-xs transition-colors ${
                daysFilter === 30
                  ? 'bg-[#171717] text-[#F7F7F4] font-medium'
                  : 'text-[#171717]/70 hover:text-[#171717]'
              }`}
            >
              Last 30 Days
            </button>
            <button
              onClick={() => setDaysFilter(7)}
              className={`px-2.5 py-1 rounded text-xs transition-colors ${
                daysFilter === 7
                  ? 'bg-[#171717] text-[#F7F7F4] font-medium'
                  : 'text-[#171717]/70 hover:text-[#171717]'
              }`}
            >
              Last 7 Days
            </button>
          </div>

          <Link
            to="/rfqs/new"
            className="flex items-center gap-1.5 px-3 py-2 rounded-md bg-[#D6FF64] text-[#171717] text-xs font-semibold hover:bg-[#D6FF64]/90 transition-colors"
          >
            <PlusCircle size={14} />
            Ingest RFQ
          </Link>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map((card, i) => {
          const Icon = card.icon;
          return (
            <Link
              key={i}
              to={card.link}
              className={`p-5 rounded-lg border transition-all bg-white hover:border-[#171717] ${
                card.highlight ? 'border-[#171717] ring-1 ring-[#171717]' : 'border-[#171717]/15'
              }`}
            >
              <div className="flex items-center justify-between text-[#171717]/60 text-xs mb-2">
                <span>{card.title}</span>
                <Icon size={16} className="text-[#171717]" />
              </div>
              <div className="text-2xl font-bold tracking-tight text-[#171717]">
                {card.value}
              </div>
              <div className="text-[11px] text-[#171717]/50 mt-1 flex items-center justify-between">
                <span>{card.sub}</span>
                <ArrowUpRight size={12} className="text-[#171717]/40" />
              </div>
            </Link>
          );
        })}
      </div>

      {/* Charts & Activity Stream */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Trend Chart: 2 Columns */}
        <div className="lg:col-span-2 bg-white p-6 rounded-lg border border-[#171717]/15">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-xs font-semibold uppercase tracking-wider text-[#171717]/70">
                Monthly Quotation Volume & Value
              </h2>
              <span className="text-[11px] text-[#171717]/50">
                Real quotation counts calculated from database records
              </span>
            </div>
          </div>

          <div className="h-64 w-full">
            {metrics?.monthly_trends && metrics.monthly_trends.some((t) => t.count > 0) ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={metrics.monthly_trends}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="month" stroke="#888888" fontSize={11} />
                  <YAxis stroke="#888888" fontSize={11} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#171717',
                      color: '#F7F7F4',
                      borderRadius: '4px',
                      fontSize: '11px',
                    }}
                  />
                  <Bar dataKey="count" fill="#171717" radius={[2, 2, 0, 0]} name="Quotes Created" />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex flex-col items-center justify-center h-full text-center p-6 border border-dashed border-[#171717]/10 rounded bg-[#F7F7F4]/40">
                <FileText size={28} className="text-[#171717]/30 mb-2" />
                <p className="text-xs font-medium text-[#171717]/70">No historical quotations found</p>
                <p className="text-[11px] text-[#171717]/50 max-w-xs mt-1">
                  Upload an RFQ to generate commercial quotations and begin tracking volume.
                </p>
                <Link
                  to="/rfqs/new"
                  className="mt-3 px-3 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-medium"
                >
                  Create Demo RFQ
                </Link>
              </div>
            )}
          </div>
        </div>

        {/* Recent Activity Timeline: 1 Column */}
        <div className="bg-white p-6 rounded-lg border border-[#171717]/15 flex flex-col">
          <div className="flex items-center justify-between mb-4 pb-2 border-b border-[#171717]/10">
            <h2 className="text-xs font-semibold uppercase tracking-wider text-[#171717]/70 flex items-center gap-1.5">
              <Activity size={14} className="text-[#171717]" />
              Audit & Activity Stream
            </h2>
          </div>

          <div className="flex-1 overflow-y-auto space-y-3">
            {metrics?.recent_activity && metrics.recent_activity.length > 0 ? (
              metrics.recent_activity.map((act) => (
                <div key={act.id} className="text-xs pb-3 border-b border-[#171717]/5 last:border-b-0">
                  <div className="font-medium text-[#171717] flex items-center justify-between">
                    <span>{act.title}</span>
                    <span className="text-[10px] text-[#171717]/40 font-mono">
                      {new Date(act.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </span>
                  </div>
                  <div className="text-[11px] text-[#171717]/60 mt-0.5">
                    {act.subtitle}
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-10 text-[11px] text-[#171717]/50">
                No recent activity recorded yet.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
