import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  FileText,
  CheckCircle2,
  Clock,
  Send,
  XCircle,
  Download,
  AlertCircle,
  Plus,
  Trash2,
  Mail,
  ShieldCheck,
  Calendar,
  Building2,
  FileCheck,
  ExternalLink,
  History
} from 'lucide-react';
import { api } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { Quotation, QuotationLineItem } from '../types';

export const QuotationDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { user, isAdmin } = useAuth();
  const [quotation, setQuotation] = useState<Quotation | null>(null);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [actionMessage, setActionMessage] = useState<{ text: string; type: 'success' | 'error' } | null>(null);

  // Email delivery modal
  const [showEmailModal, setShowEmailModal] = useState(false);
  const [emailStatus, setEmailStatus] = useState<string | null>(null);

  // Approval modal
  const [showRejectModal, setShowRejectModal] = useState(false);
  const [rejectReason, setRejectReason] = useState('');

  // Follow-up modal
  const [showFollowUpModal, setShowFollowUpModal] = useState(false);
  const [followUpDate, setFollowUpDate] = useState(
    new Date(Date.now() + 5 * 24 * 60 * 60 * 1000).toISOString().split('T')[0]
  );
  const [followUpNotes, setFollowUpNotes] = useState('');

  useEffect(() => {
    if (id) fetchQuotation();
  }, [id]);

  const fetchQuotation = async () => {
    if (!id) return;
    setLoading(true);
    try {
      const data = await api.getQuotation(id);
      setQuotation(data);
    } catch (err: any) {
      setActionMessage({ text: err.message, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitForApproval = async () => {
    if (!id) return;
    setActionLoading(true);
    try {
      await api.submitQuotationForApproval(id);
      setActionMessage({ text: 'Quotation submitted for managerial approval.', type: 'success' });
      await fetchQuotation();
    } catch (err: any) {
      setActionMessage({ text: err.message, type: 'error' });
    } finally {
      setActionLoading(false);
    }
  };

  const handleApprove = async () => {
    if (!id) return;
    setActionLoading(true);
    try {
      await api.approveQuotation(id, 'Approved by Administrator');
      setActionMessage({ text: 'Quotation approved successfully. Ready for dispatch.', type: 'success' });
      await fetchQuotation();
    } catch (err: any) {
      setActionMessage({ text: err.message, type: 'error' });
    } finally {
      setActionLoading(false);
    }
  };

  const handleReject = async () => {
    if (!id || !rejectReason.trim()) return;
    setActionLoading(true);
    try {
      await api.rejectQuotation(id, rejectReason);
      setShowRejectModal(false);
      setActionMessage({ text: 'Quotation rejected with reason noted.', type: 'success' });
      await fetchQuotation();
    } catch (err: any) {
      setActionMessage({ text: err.message, type: 'error' });
    } finally {
      setActionLoading(false);
    }
  };

  const handleSendEmail = async () => {
    if (!id) return;
    setActionLoading(true);
    try {
      const res = await api.sendQuotationEmail(id);
      setEmailStatus(`Delivered to ${res.recipient} (SMTP Status: ${res.status})`);
      await fetchQuotation();
    } catch (err: any) {
      setEmailStatus(`Delivery error: ${err.message}`);
    } finally {
      setActionLoading(false);
    }
  };

  const handleCreateFollowUp = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id) return;
    setActionLoading(true);
    try {
      await api.createFollowUp({
        quotation_id: id,
        scheduled_date: followUpDate,
        title: `Follow-up on Quote ${quotation?.quotation_number}`,
        notes: followUpNotes,
      });
      setShowFollowUpModal(false);
      setActionMessage({ text: 'Follow-up reminder scheduled successfully.', type: 'success' });
    } catch (err: any) {
      setActionMessage({ text: err.message, type: 'error' });
    } finally {
      setActionLoading(false);
    }
  };

  if (loading || !quotation) {
    return (
      <div className="flex items-center justify-center h-64 text-xs text-[#171717]/60">
        Loading Commercial Quotation...
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-6xl mx-auto pb-16">
      {/* Top Banner & Status */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-[#171717]/10 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono font-bold px-2 py-0.5 rounded bg-[#171717] text-[#D6FF64]">
              {quotation.quotation_number}
            </span>
            <span className="text-xs text-[#171717]/60 font-mono">
              Rev {quotation.current_revision_number}
            </span>
            <span className="text-xs text-[#171717]/40">•</span>
            <span className="text-xs font-semibold uppercase tracking-wider text-[#171717]">
              {quotation.status.replace('_', ' ')}
            </span>
          </div>
          <h1 className="text-xl font-bold tracking-tight text-[#171717] mt-1">
            Commercial Quotation for {quotation.customer?.company_name || 'Customer'}
          </h1>
        </div>

        {/* Action Controls */}
        <div className="flex flex-wrap items-center gap-2">
          {quotation.status === 'draft' && (
            <button
              onClick={handleSubmitForApproval}
              disabled={actionLoading}
              className="px-3 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90 disabled:opacity-50"
            >
              Submit for Approval
            </button>
          )}

          {quotation.status === 'pending_approval' && isAdmin && (
            <>
              <button
                onClick={handleApprove}
                disabled={actionLoading}
                className="px-3 py-1.5 rounded bg-[#D6FF64] text-[#171717] text-xs font-bold hover:bg-[#D6FF64]/90 disabled:opacity-50 flex items-center gap-1"
              >
                <CheckCircle2 size={13} />
                Approve Quotation
              </button>
              <button
                onClick={() => setShowRejectModal(true)}
                disabled={actionLoading}
                className="px-3 py-1.5 rounded bg-red-100 text-red-800 text-xs font-semibold hover:bg-red-200 disabled:opacity-50 flex items-center gap-1"
              >
                <XCircle size={13} />
                Reject
              </button>
            </>
          )}

          {/* Download PDF button */}
          <a
            href={`/api/v1/quotations/${quotation.id}/download-pdf`}
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded border border-[#171717]/20 bg-white text-xs font-medium text-[#171717] hover:border-[#171717]"
          >
            <Download size={13} />
            Download PDF
          </a>

          {/* Send Email modal toggle */}
          <button
            onClick={() => setShowEmailModal(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90"
          >
            <Send size={13} className="text-[#D6FF64]" />
            Send to Customer
          </button>

          {/* Follow-up button */}
          <button
            onClick={() => setShowFollowUpModal(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded border border-[#171717]/20 bg-white text-xs font-medium text-[#171717] hover:border-[#171717]"
          >
            <Calendar size={13} />
            Set Follow-up
          </button>
        </div>
      </div>

      {actionMessage && (
        <div
          className={`p-3 rounded text-xs flex items-center gap-2 ${
            actionMessage.type === 'success'
              ? 'bg-[#D6FF64]/40 border border-[#171717]/20 text-[#171717]'
              : 'bg-red-50 border border-red-200 text-red-700'
          }`}
        >
          {actionMessage.type === 'success' ? <CheckCircle2 size={14} /> : <AlertCircle size={14} />}
          <span>{actionMessage.text}</span>
        </div>
      )}

      {/* Main Quotation Sheet Layout (Matches Brand & Printable Layout) */}
      <div className="bg-white p-8 rounded-lg border border-[#171717]/15 shadow-sm space-y-6">
        {/* Meta Header */}
        <div className="flex flex-col sm:flex-row justify-between pb-6 border-b border-[#171717]/10 gap-6">
          <div>
            <div className="text-xs uppercase tracking-wider font-bold text-[#171717]/60">
              Quotation Issued By
            </div>
            <div className="font-bold text-sm text-[#171717] mt-1">
              Haverkie Industrial AI Systems Ltd.
            </div>
            <div className="text-xs text-[#171717]/70 leading-relaxed mt-0.5">
              Haverkie Tech Park, Sector 18, Hinjewadi Phase 1, Pune, Maharashtra 411057<br />
              GSTIN: <strong>27AABCU9603R1ZM</strong> | State Code: 27 (Maharashtra)<br />
              Email: contact@haverkie.ai
            </div>
          </div>

          <div className="sm:text-right">
            <div className="text-xs uppercase tracking-wider font-bold text-[#171717]/60">
              Quotation Details
            </div>
            <div className="text-xs text-[#171717]/80 mt-1 leading-relaxed">
              Date: <strong>{new Date(quotation.created_at).toLocaleDateString()}</strong><br />
              Validity: <strong>{quotation.valid_until_date || '30 days from issue'}</strong><br />
              Currency: <strong>{quotation.currency} (INR)</strong><br />
              Tax Regime: <strong>{quotation.is_interstate ? 'Interstate (IGST)' : 'Intrastate (CGST + SGST)'}</strong>
            </div>
          </div>
        </div>

        {/* Customer Box */}
        <div className="p-4 rounded bg-[#F7F7F4] border border-[#171717]/10">
          <div className="text-[10px] font-bold uppercase tracking-wider text-[#171717]/60">
            Bill To / Consignee
          </div>
          <div className="font-bold text-xs text-[#171717] mt-1">
            {quotation.customer?.company_name || 'Apex Industrial Machinery Ltd.'}
          </div>
          <div className="text-xs text-[#171717]/70 mt-0.5">
            Attn: {quotation.customer?.contact_person || 'Procurement Manager'} ({quotation.customer?.email})<br />
            Address: {quotation.customer?.billing_address || 'Plot 44, MIDC Bhosari Industrial Area, Pune'}<br />
            Place of Supply: <strong>{quotation.place_of_supply}</strong> | GSTIN: {quotation.customer?.gstin || '27AABCA1234P1Z5'}
          </div>
        </div>

        {/* Line Items Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#171717] text-[#F7F7F4] text-[10px] uppercase font-semibold">
              <tr>
                <th className="py-2.5 px-3">#</th>
                <th className="py-2.5 px-3">Description & Specifications</th>
                <th className="py-2.5 px-3 text-center">HSN</th>
                <th className="py-2.5 px-3 text-right">Qty</th>
                <th className="py-2.5 px-3 text-right">Unit Price</th>
                <th className="py-2.5 px-3 text-right">Disc %</th>
                <th className="py-2.5 px-3 text-right">Taxable Amt</th>
                <th className="py-2.5 px-3 text-right">GST %</th>
                <th className="py-2.5 px-3 text-right">Line Total</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#171717]/10">
              {quotation.line_items.map((line) => (
                <tr key={line.id} className="hover:bg-[#F7F7F4]/40">
                  <td className="py-3 px-3 font-mono font-medium">{line.line_number}</td>
                  <td className="py-3 px-3">
                    <div className="font-semibold text-[#171717]">{line.item_name}</div>
                    {line.description && (
                      <div className="text-[11px] text-[#171717]/60 mt-0.5">{line.description}</div>
                    )}
                  </td>
                  <td className="py-3 px-3 text-center font-mono text-[11px] text-[#171717]/70">
                    {line.hsn_code || '8481'}
                  </td>
                  <td className="py-3 px-3 text-right font-mono font-medium">
                    {line.quantity} {line.unit}
                  </td>
                  <td className="py-3 px-3 text-right font-mono">
                    ₹{Number(line.unit_price).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                  </td>
                  <td className="py-3 px-3 text-right font-mono text-[11px] text-[#171717]/70">
                    {Number(line.discount_percent).toFixed(1)}%
                  </td>
                  <td className="py-3 px-3 text-right font-mono font-medium">
                    ₹{Number(line.taxable_amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                  </td>
                  <td className="py-3 px-3 text-right font-mono text-[11px] text-[#171717]/70">
                    {Number(line.tax_rate_percent).toFixed(0)}%
                  </td>
                  <td className="py-3 px-3 text-right font-mono font-bold text-[#171717]">
                    ₹{Number(line.line_total).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Commercial Breakdown & Totals */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-8 pt-4 border-t border-[#171717]/10">
          <div className="space-y-3 text-xs">
            <div className="font-semibold text-[#171717] uppercase tracking-wider text-[11px]">
              Commercial Terms & Notes
            </div>
            <div className="p-3 bg-[#F7F7F4] rounded border border-[#171717]/10 text-[11px] text-[#171717]/80 whitespace-pre-line leading-relaxed">
              {quotation.customer_notes ||
                '1. Validity: 30 days from quotation issue date.\n2. Payment Terms: 30 days net from invoice date.\n3. Taxes: GST as applicable.'}
            </div>
          </div>

          <div className="space-y-2 text-xs">
            <div className="flex justify-between py-1 text-[#171717]/70">
              <span>Taxable Subtotal:</span>
              <span className="font-mono font-medium">
                ₹{Number(quotation.taxable_amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
              </span>
            </div>

            {quotation.is_interstate ? (
              <div className="flex justify-between py-1 text-[#171717]/70">
                <span>Integrated GST (IGST 18%):</span>
                <span className="font-mono font-medium">
                  ₹{Number(quotation.igst_amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                </span>
              </div>
            ) : (
              <>
                <div className="flex justify-between py-1 text-[#171717]/70">
                  <span>Central GST (CGST 9%):</span>
                  <span className="font-mono font-medium">
                    ₹{Number(quotation.cgst_amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                  </span>
                </div>
                <div className="flex justify-between py-1 text-[#171717]/70">
                  <span>State GST (SGST 9%):</span>
                  <span className="font-mono font-medium">
                    ₹{Number(quotation.sgst_amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                  </span>
                </div>
              </>
            )}

            {Number(quotation.shipping_amount) > 0 && (
              <div className="flex justify-between py-1 text-[#171717]/70">
                <span>Freight / Packing:</span>
                <span className="font-mono font-medium">
                  ₹{Number(quotation.shipping_amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                </span>
              </div>
            )}

            <div className="flex justify-between py-2 border-t-2 border-b-2 border-[#171717] font-bold text-sm text-[#171717] bg-[#F7F7F4] px-2 rounded">
              <span>Grand Total Amount:</span>
              <span className="font-mono">
                ₹{Number(quotation.grand_total_amount).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
              </span>
            </div>
          </div>
        </div>

        {/* Revision History */}
        {quotation.revisions && quotation.revisions.length > 0 && (
          <div className="pt-6 border-t border-[#171717]/10">
            <h3 className="text-xs font-bold uppercase tracking-wider text-[#171717]/60 flex items-center gap-1.5 mb-2">
              <History size={13} /> Revision Audit History
            </h3>
            <div className="space-y-1.5 text-[11px]">
              {quotation.revisions.map((rev) => (
                <div key={rev.id} className="flex justify-between p-2 rounded bg-[#F7F7F4]/60 border border-[#171717]/5">
                  <span className="font-semibold text-[#171717]">Revision {rev.revision_number}: {rev.change_summary}</span>
                  <span className="font-mono text-[#171717]/50">
                    ₹{Number(rev.total_amount).toLocaleString('en-IN')} • {new Date(rev.created_at).toLocaleDateString()}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Modal: Send Email */}
      {showEmailModal && (
        <div className="fixed inset-0 bg-[#171717]/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-lg border border-[#171717]/20 p-6 max-w-lg w-full space-y-4">
            <div className="flex justify-between items-center border-b border-[#171717]/10 pb-3">
              <h2 className="text-sm font-bold text-[#171717] flex items-center gap-1.5">
                <Send size={15} /> Send Quotation via Email (SMTP Mailpit)
              </h2>
              <button onClick={() => setShowEmailModal(false)} className="text-[#171717]/50 hover:text-[#171717]">
                ✕
              </button>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <label className="text-[11px] text-[#171717]/60 block">Recipient:</label>
                <div className="font-mono font-medium text-[#171717]">
                  {quotation.customer?.email || 'procurement@apexindustrial.com'}
                </div>
              </div>
              <div>
                <label className="text-[11px] text-[#171717]/60 block">Attachment:</label>
                <div className="font-mono text-[#171717] flex items-center gap-1">
                  <FileText size={12} />
                  Quotation_{quotation.quotation_number}_Rev{quotation.current_revision_number}.pdf
                </div>
              </div>
              <div className="p-3 bg-[#F7F7F4] rounded border border-[#171717]/10 text-[11px] text-[#171717]/70">
                Notice: In local development, the quotation will be dispatched to local Mailpit inbox (port 1025). No real customer emails are sent from demo data.
              </div>

              {emailStatus && (
                <div className="p-2.5 rounded bg-[#D6FF64]/40 border border-[#171717]/20 font-medium text-xs text-[#171717]">
                  {emailStatus}
                </div>
              )}
            </div>

            <div className="flex justify-end gap-2 pt-2 border-t border-[#171717]/10">
              <button
                onClick={() => setShowEmailModal(false)}
                className="px-3 py-1.5 rounded border border-[#171717]/20 text-xs font-medium"
              >
                Close
              </button>
              <button
                onClick={handleSendEmail}
                disabled={actionLoading}
                className="px-4 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90 disabled:opacity-50"
              >
                {actionLoading ? 'Dispatching...' : 'Confirm & Dispatch Email'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Modal: Reject Reason */}
      {showRejectModal && (
        <div className="fixed inset-0 bg-[#171717]/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-lg border border-[#171717]/20 p-6 max-w-md w-full space-y-4">
            <h2 className="text-sm font-bold text-[#171717]">Reject Quotation</h2>
            <textarea
              rows={3}
              placeholder="State reason for rejecting quotation..."
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
              className="w-full p-2 text-xs bg-[#F7F7F4] border border-[#171717]/20 rounded outline-none"
            />
            <div className="flex justify-end gap-2">
              <button
                onClick={() => setShowRejectModal(false)}
                className="px-3 py-1.5 rounded border border-[#171717]/20 text-xs"
              >
                Cancel
              </button>
              <button
                onClick={handleReject}
                disabled={!rejectReason.trim()}
                className="px-4 py-1.5 rounded bg-red-600 text-white text-xs font-semibold hover:bg-red-700 disabled:opacity-50"
              >
                Confirm Rejection
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Modal: Schedule Follow-up */}
      {showFollowUpModal && (
        <div className="fixed inset-0 bg-[#171717]/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-lg border border-[#171717]/20 p-6 max-w-md w-full space-y-4">
            <h2 className="text-sm font-bold text-[#171717]">Schedule Quotation Follow-up</h2>
            <form onSubmit={handleCreateFollowUp} className="space-y-3 text-xs">
              <div>
                <label className="text-[11px] text-[#171717]/60 block mb-1">Follow-up Target Date:</label>
                <input
                  type="date"
                  required
                  value={followUpDate}
                  onChange={(e) => setFollowUpDate(e.target.value)}
                  className="w-full px-3 py-1.5 bg-[#F7F7F4] border border-[#171717]/20 rounded"
                />
              </div>
              <div>
                <label className="text-[11px] text-[#171717]/60 block mb-1">Notes & Objective:</label>
                <textarea
                  rows={3}
                  value={followUpNotes}
                  onChange={(e) => setFollowUpNotes(e.target.value)}
                  placeholder="Check with procurement lead regarding technical clearance and PO timeline..."
                  className="w-full p-2 bg-[#F7F7F4] border border-[#171717]/20 rounded"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowFollowUpModal(false)}
                  className="px-3 py-1.5 rounded border border-[#171717]/20 text-xs"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold"
                >
                  Schedule Follow-up
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
