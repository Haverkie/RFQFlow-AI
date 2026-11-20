import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  FileText,
  Clock,
  CheckCircle2,
  Send,
  XCircle,
  Download,
  ChevronRight,
  Filter,
  PlusCircle
} from 'lucide-react';
import { api } from '../api/client';
import { Quotation } from '../types';

export const QuotationList: React.FC = () => {
  const [quotations, setQuotations] = useState<Quotation[]>([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('');

  useEffect(() => {
    fetchQuotations();
  }, [statusFilter]);

  const fetchQuotations = async () => {
    setLoading(true);
    try {
      const data = await api.getQuotations({
        status: statusFilter || undefined,
      });
      setQuotations(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'approved':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-[#D6FF64] text-[#171717]">
            <CheckCircle2 size={10} /> APPROVED
          </span>
        );
      case 'pending_approval':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-amber-100 text-amber-900">
            <Clock size={10} /> PENDING APPROVAL
          </span>
        );
      case 'sent':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-blue-100 text-blue-900">
            <Send size={10} /> SENT
          </span>
        );
      case 'accepted':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-100 text-emerald-900">
            <CheckCircle2 size={10} /> ACCEPTED
          </span>
        );
      case 'rejected':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-red-100 text-red-900">
            <XCircle size={10} /> REJECTED
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-semibold bg-gray-100 text-gray-800">
            DRAFT
          </span>
        );
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-[#171717]">
            Commercial Quotations
          </h1>
          <p className="text-xs text-[#171717]/60 mt-0.5">
            Deterministic decimal financial pricing, GST calculation, managerial approvals, and PDF delivery.
          </p>
        </div>

        <Link
          to="/rfqs"
          className="flex items-center gap-1.5 px-3 py-2 rounded-md bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90 transition-colors"
        >
          <PlusCircle size={14} className="text-[#D6FF64]" />
          Build Quote from RFQ
        </Link>
      </div>

      {/* Filter Bar */}
      <div className="flex items-center justify-between bg-white p-3 rounded-lg border border-[#171717]/15">
        <div className="flex items-center gap-2">
          <Filter size={14} className="text-[#171717]/50" />
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-2.5 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/15 rounded text-[#171717] outline-none"
          >
            <option value="">All Quotation Statuses</option>
            <option value="draft">Draft</option>
            <option value="pending_approval">Pending Approval</option>
            <option value="approved">Approved</option>
            <option value="sent">Sent</option>
            <option value="accepted">Accepted</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>

        <div className="text-xs text-[#171717]/60 font-medium">
          Total Quotes: {quotations.length}
        </div>
      </div>

      {/* Table */}
      <div className="bg-white rounded-lg border border-[#171717]/15 overflow-hidden shadow-sm">
        {loading ? (
          <div className="p-12 text-center text-xs text-[#171717]/60">Loading Quotations...</div>
        ) : quotations.length === 0 ? (
          <div className="p-12 text-center">
            <FileText size={32} className="mx-auto text-[#171717]/30 mb-3" />
            <p className="text-xs font-semibold text-[#171717]">No Quotations Found</p>
            <p className="text-[11px] text-[#171717]/50 mt-1 max-w-sm mx-auto">
              Open an RFQ and click 'Generate Quotation' to build a complete commercial quote.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#171717] text-[#F7F7F4] uppercase font-semibold text-[10px] tracking-wider">
                <tr>
                  <th className="py-3 px-4">Quote #</th>
                  <th className="py-3 px-4">Revision</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4">Tax Type</th>
                  <th className="py-3 px-4 text-right">Taxable Subtotal</th>
                  <th className="py-3 px-4 text-right">Grand Total</th>
                  <th className="py-3 px-4">Valid Until</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#171717]/10">
                {quotations.map((q) => (
                  <tr key={q.id} className="hover:bg-[#F7F7F4]/60 transition-colors">
                    <td className="py-3 px-4 font-mono font-bold text-[#171717]">
                      {q.quotation_number}
                    </td>
                    <td className="py-3 px-4 font-mono text-[11px] text-[#171717]/70">
                      Rev {q.current_revision_number}
                    </td>
                    <td className="py-3 px-4">{getStatusBadge(q.status)}</td>
                    <td className="py-3 px-4 text-[11px] text-[#171717]/70">
                      {q.is_interstate ? 'IGST (Interstate)' : 'CGST+SGST (Intrastate)'}
                    </td>
                    <td className="py-3 px-4 text-right font-mono text-[#171717]/80">
                      ₹{Number(q.taxable_amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                    </td>
                    <td className="py-3 px-4 text-right font-mono font-bold text-[#171717]">
                      ₹{Number(q.grand_total_amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                    </td>
                    <td className="py-3 px-4 text-[11px] text-[#171717]/60">
                      {q.valid_until_date || '30 days'}
                    </td>
                    <td className="py-3 px-4 text-right space-x-2">
                      <Link
                        to={`/quotations/${q.id}`}
                        className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-[#F7F7F4] border border-[#171717]/20 text-[#171717] hover:border-[#171717] transition-all text-[11px] font-medium"
                      >
                        Open Editor
                        <ChevronRight size={12} />
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
