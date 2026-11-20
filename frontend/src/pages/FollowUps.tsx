import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Clock,
  CheckCircle2,
  AlertTriangle,
  MessageSquare,
  ChevronRight,
  Filter,
  Calendar,
  Building2
} from 'lucide-react';
import { api } from '../api/client';
import { FollowUp } from '../types';

export const FollowUps: React.FC = () => {
  const [followUps, setFollowUps] = useState<FollowUp[]>([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('');

  // Complete Modal
  const [selectedFollowUp, setSelectedFollowUp] = useState<FollowUp | null>(null);
  const [customerResponse, setCustomerResponse] = useState('');
  const [quotationOutcome, setQuotationOutcome] = useState<'accepted' | 'rejected' | ''>('');

  useEffect(() => {
    fetchFollowUps();
  }, [statusFilter]);

  const fetchFollowUps = async () => {
    setLoading(true);
    try {
      const data = await api.getFollowUps({ status: statusFilter || undefined });
      setFollowUps(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleCompleteSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFollowUp) return;
    try {
      await api.completeFollowUp(
        selectedFollowUp.id,
        customerResponse,
        quotationOutcome || undefined
      );
      setSelectedFollowUp(null);
      setCustomerResponse('');
      setQuotationOutcome('');
      await fetchFollowUps();
    } catch (err: any) {
      alert(`Error updating follow-up: ${err.message}`);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'completed':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-100 text-emerald-900">
            <CheckCircle2 size={10} /> COMPLETED
          </span>
        );
      case 'overdue':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-red-100 text-red-900">
            <AlertTriangle size={10} /> OVERDUE
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-amber-100 text-amber-900">
            <Clock size={10} /> PENDING
          </span>
        );
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-16">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-[#171717]">
            Quotation Follow-Up Operations
          </h1>
          <p className="text-xs text-[#171717]/60 mt-0.5">
            Track client commercial feedback, schedule reminders, and record quotation acceptance/rejection outcomes.
          </p>
        </div>
      </div>

      {/* Filter */}
      <div className="flex items-center justify-between bg-white p-3 rounded-lg border border-[#171717]/15">
        <div className="flex items-center gap-2">
          <Filter size={14} className="text-[#171717]/50" />
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-2.5 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/15 rounded text-[#171717] outline-none"
          >
            <option value="">All Follow-up States</option>
            <option value="pending">Pending</option>
            <option value="overdue">Overdue</option>
            <option value="completed">Completed</option>
          </select>
        </div>
        <div className="text-xs text-[#171717]/60 font-medium">
          Total Reminders: {followUps.length}
        </div>
      </div>

      {/* Table */}
      <div className="bg-white rounded-lg border border-[#171717]/15 overflow-hidden shadow-sm">
        {loading ? (
          <div className="p-12 text-center text-xs text-[#171717]/60">Loading follow-ups...</div>
        ) : followUps.length === 0 ? (
          <div className="p-12 text-center">
            <Clock size={32} className="mx-auto text-[#171717]/30 mb-3" />
            <p className="text-xs font-semibold text-[#171717]">No Follow-up Tasks</p>
            <p className="text-[11px] text-[#171717]/50 mt-1">
              Follow-ups are created from quotation details to ensure timely client engagement.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#171717] text-[#F7F7F4] uppercase font-semibold text-[10px] tracking-wider">
                <tr>
                  <th className="py-3 px-4">Scheduled Date</th>
                  <th className="py-3 px-4">Title & Objective</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4">Client Feedback</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#171717]/10">
                {followUps.map((fu) => (
                  <tr key={fu.id} className="hover:bg-[#F7F7F4]/60 transition-colors">
                    <td className="py-3 px-4 font-mono font-medium text-[#171717]">
                      {fu.scheduled_date}
                    </td>
                    <td className="py-3 px-4">
                      <div className="font-semibold text-[#171717]">{fu.title}</div>
                      {fu.notes && (
                        <div className="text-[11px] text-[#171717]/60 mt-0.5">{fu.notes}</div>
                      )}
                    </td>
                    <td className="py-3 px-4">{getStatusBadge(fu.status)}</td>
                    <td className="py-3 px-4 text-[11px] text-[#171717]/70">
                      {fu.customer_response || 'Pending customer communication'}
                    </td>
                    <td className="py-3 px-4 text-right space-x-2">
                      <Link
                        to={`/quotations/${fu.quotation_id}`}
                        className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-[#F7F7F4] border border-[#171717]/20 text-[#171717] hover:border-[#171717] text-[11px] font-medium"
                      >
                        View Quote
                      </Link>
                      {fu.status !== 'completed' && (
                        <button
                          onClick={() => setSelectedFollowUp(fu)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-[#171717] text-[#F7F7F4] hover:bg-[#171717]/90 text-[11px] font-medium"
                        >
                          <CheckCircle2 size={11} className="text-[#D6FF64]" />
                          Record Outcome
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Record Outcome Modal */}
      {selectedFollowUp && (
        <div className="fixed inset-0 bg-[#171717]/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-lg border border-[#171717]/20 p-6 max-w-md w-full space-y-4">
            <h2 className="text-sm font-bold text-[#171717]">Record Customer Feedback</h2>
            <form onSubmit={handleCompleteSubmit} className="space-y-3 text-xs">
              <div>
                <label className="text-[11px] font-medium block mb-1">Customer Response Notes *</label>
                <textarea
                  rows={3}
                  required
                  value={customerResponse}
                  onChange={(e) => setCustomerResponse(e.target.value)}
                  placeholder="Customer confirmed PO issuance next week / requested 2% discount..."
                  className="w-full p-2 bg-[#F7F7F4] border border-[#171717]/20 rounded"
                />
              </div>

              <div>
                <label className="text-[11px] font-medium block mb-1">Update Quotation Status</label>
                <select
                  value={quotationOutcome}
                  onChange={(e) => setQuotationOutcome(e.target.value as any)}
                  className="w-full px-2 py-1.5 bg-[#F7F7F4] border border-[#171717]/20 rounded"
                >
                  <option value="">Keep current quotation status</option>
                  <option value="accepted">Mark Quotation Accepted (Won)</option>
                  <option value="rejected">Mark Quotation Rejected (Lost)</option>
                </select>
              </div>

              <div className="flex justify-end gap-2 pt-2 border-t">
                <button
                  type="button"
                  onClick={() => setSelectedFollowUp(null)}
                  className="px-3 py-1.5 rounded border text-xs"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold"
                >
                  Complete Follow-up
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
