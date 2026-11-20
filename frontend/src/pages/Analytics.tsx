import React, { useState, useEffect } from 'react';
import {
  BarChart3,
  TrendingUp,
  Percent,
  CheckCircle2,
  Clock,
  Send,
  Boxes
} from 'lucide-react';
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid
} from 'recharts';
import { api } from '../api/client';
import { DashboardMetrics } from '../types';

export const Analytics: React.FC = () => {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMetrics();
  }, []);

  const fetchMetrics = async () => {
    try {
      const data = await api.getDashboardMetrics();
      setMetrics(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const statusData = [
    { name: 'Draft', value: metrics?.draft_quotations || 0, color: '#999999' },
    { name: 'Pending Approval', value: metrics?.quotations_pending_approval || 0, color: '#171717' },
    { name: 'Sent to Client', value: metrics?.quotations_sent || 0, color: '#555555' },
    { name: 'Accepted', value: metrics?.accepted_quotations || 0, color: '#D6FF64' },
    { name: 'Rejected / Expired', value: metrics?.rejected_expired_quotations || 0, color: '#e5e5e5' },
  ].filter((d) => d.value > 0);

  const conversionRate = metrics && (metrics.quotations_sent + metrics.accepted_quotations) > 0
    ? (
        (metrics.accepted_quotations /
          (metrics.quotations_sent + metrics.accepted_quotations + metrics.rejected_expired_quotations || 1)) *
        100
      ).toFixed(1)
    : '0.0';

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-16">
      <div>
        <h1 className="text-xl font-bold tracking-tight text-[#171717]">
          Commercial Performance & Pipeline Analytics
        </h1>
        <p className="text-xs text-[#171717]/60 mt-0.5">
          Real metrics derived strictly from Postgres database records. No fabricated mock data.
        </p>
      </div>

      {/* Top 3 KPI stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="p-5 rounded-lg border border-[#171717]/15 bg-white">
          <div className="flex items-center justify-between text-xs text-[#171717]/60 mb-2">
            <span>Quotation Win Rate</span>
            <Percent size={16} className="text-[#171717]" />
          </div>
          <div className="text-2xl font-bold text-[#171717]">{conversionRate}%</div>
          <div className="text-[11px] text-[#171717]/50 mt-1">Accepted vs Total Completed</div>
        </div>

        <div className="p-5 rounded-lg border border-[#171717]/15 bg-white">
          <div className="flex items-center justify-between text-xs text-[#171717]/60 mb-2">
            <span>Average Cycle Velocity</span>
            <Clock size={16} className="text-[#171717]" />
          </div>
          <div className="text-2xl font-bold text-[#171717]">
            {metrics?.average_processing_time_hours ?? 0} hrs
          </div>
          <div className="text-[11px] text-[#171717]/50 mt-1">RFQ Ingestion to Quote Draft</div>
        </div>

        <div className="p-5 rounded-lg border border-[#171717]/15 bg-white">
          <div className="flex items-center justify-between text-xs text-[#171717]/60 mb-2">
            <span>Total Value Generated</span>
            <TrendingUp size={16} className="text-[#171717]" />
          </div>
          <div className="text-2xl font-bold text-[#171717]">
            ₹{Number(metrics?.total_quoted_value || 0).toLocaleString('en-IN', { maximumFractionDigits: 0 })}
          </div>
          <div className="text-[11px] text-[#171717]/50 mt-1">Across all approved quotations</div>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-lg border border-[#171717]/15">
          <h2 className="text-xs font-bold uppercase tracking-wider text-[#171717] mb-2">
            Quotation Status Distribution
          </h2>
          <div className="h-64 flex items-center justify-center">
            {statusData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={statusData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    outerRadius={80}
                    label
                  >
                    {statusData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} stroke="#171717" />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#171717',
                      color: '#F7F7F4',
                      borderRadius: '4px',
                      fontSize: '11px',
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="text-xs text-[#171717]/50">No status data recorded yet.</div>
            )}
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg border border-[#171717]/15">
          <h2 className="text-xs font-bold uppercase tracking-wider text-[#171717] mb-2">
            Monthly Quoted Value (INR)
          </h2>
          <div className="h-64">
            {metrics?.monthly_trends && metrics.monthly_trends.some((t) => Number(t.total_value) > 0) ? (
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
                  <Bar dataKey="total_value" fill="#D6FF64" stroke="#171717" name="Total Value (INR)" />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-xs text-[#171717]/50">
                Generate and approve quotations to see monthly pipeline trends.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
