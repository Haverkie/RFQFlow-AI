import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  PlusCircle,
  Search,
  FileSpreadsheet,
  FileText,
  Mail,
  ChevronRight,
  Filter
} from 'lucide-react';
import { api } from '../api/client';
import { RFQ } from '../types';

export const RfqList: React.FC = () => {
  const [rfqs, setRfqs] = useState<RFQ[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('');

  useEffect(() => {
    fetchRfqs();
  }, [statusFilter]);

  const fetchRfqs = async () => {
    setLoading(true);
    try {
      const data = await api.getRfqs({
        status: statusFilter || undefined,
        search: search || undefined,
      });
      setRfqs(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    fetchRfqs();
  };

  const getSourceIcon = (source: string) => {
    switch (source) {
      case 'pdf_upload':
        return (
          <span title="PDF Document">
            <FileText size={14} className="text-[#171717]" />
          </span>
        );
      case 'email_text':
        return (
          <span title="Customer Email">
            <Mail size={14} className="text-[#171717]" />
          </span>
        );
      default:
        return (
          <span title="Manual Entry">
            <FileSpreadsheet size={14} className="text-[#171717]" />
          </span>
        );
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'matched':
      case 'quoted':
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-[#D6FF64] text-[#171717]">
            {status.toUpperCase()}
          </span>
        );
      case 'extracted':
      case 'quoting':
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-[#171717]/10 text-[#171717]">
            {status.toUpperCase()}
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-gray-100 text-gray-700">
            {status.toUpperCase()}
          </span>
        );
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-[#171717]">
            Customer Inquiries & RFQs
          </h1>
          <p className="text-xs text-[#171717]/60 mt-0.5">
            Manage incoming inquiries, multi-page PDFs, customer emails, and AI extraction workflows.
          </p>
        </div>

        <Link
          to="/rfqs/new"
          className="flex items-center gap-1.5 px-3 py-2 rounded-md bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90 transition-colors"
        >
          <PlusCircle size={14} className="text-[#D6FF64]" />
          Create / Upload RFQ
        </Link>
      </div>

      {/* Filter and Search Bar */}
      <div className="flex flex-col sm:flex-row items-center gap-3 bg-white p-3 rounded-lg border border-[#171717]/15">
        <form onSubmit={handleSearchSubmit} className="relative flex-1 w-full">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[#171717]/40" />
          <input
            type="text"
            placeholder="Search by RFQ number, company name, or customer..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/15 rounded focus:border-[#171717] outline-none"
          />
        </form>

        <div className="flex items-center gap-2 w-full sm:w-auto">
          <Filter size={14} className="text-[#171717]/50" />
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-2.5 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/15 rounded text-[#171717] outline-none"
          >
            <option value="">All Statuses</option>
            <option value="new">New</option>
            <option value="extracted">Extracted</option>
            <option value="matched">Matched</option>
            <option value="quoting">Quoting</option>
            <option value="quoted">Quoted</option>
          </select>
        </div>
      </div>

      {/* RFQ Data Table */}
      <div className="bg-white rounded-lg border border-[#171717]/15 overflow-hidden shadow-sm">
        {loading ? (
          <div className="p-12 text-center text-xs text-[#171717]/60">Loading RFQs...</div>
        ) : rfqs.length === 0 ? (
          <div className="p-12 text-center">
            <FileSpreadsheet size={32} className="mx-auto text-[#171717]/30 mb-3" />
            <p className="text-xs font-semibold text-[#171717]">No RFQs Found</p>
            <p className="text-[11px] text-[#171717]/50 mt-1 max-w-sm mx-auto">
              No matching customer inquiries in the system. Upload an industrial RFQ PDF or paste customer inquiry text.
            </p>
            <Link
              to="/rfqs/new"
              className="mt-4 inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-medium"
            >
              <PlusCircle size={13} className="text-[#D6FF64]" />
              New RFQ Ingestion
            </Link>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#171717] text-[#F7F7F4] uppercase font-semibold text-[10px] tracking-wider">
                <tr>
                  <th className="py-3 px-4">RFQ Ref #</th>
                  <th className="py-3 px-4">Customer & Company</th>
                  <th className="py-3 px-4">Source</th>
                  <th className="py-3 px-4 text-center">Line Items</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4">Received Date</th>
                  <th className="py-3 px-4 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#171717]/10">
                {rfqs.map((rfq) => (
                  <tr key={rfq.id} className="hover:bg-[#F7F7F4]/60 transition-colors">
                    <td className="py-3 px-4 font-mono font-medium text-[#171717]">
                      {rfq.rfq_number}
                    </td>
                    <td className="py-3 px-4">
                      <div className="font-medium text-[#171717]">{rfq.company_name}</div>
                      <div className="text-[11px] text-[#171717]/50">{rfq.customer_name} ({rfq.customer_email})</div>
                    </td>
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-1.5">
                        {getSourceIcon(rfq.source_channel)}
                        <span className="capitalize text-[11px] text-[#171717]/70">
                          {rfq.source_channel.replace('_', ' ')}
                        </span>
                      </div>
                    </td>
                    <td className="py-3 px-4 text-center font-semibold">
                      {rfq.line_items ? rfq.line_items.length : 0}
                    </td>
                    <td className="py-3 px-4">
                      {getStatusBadge(rfq.status)}
                    </td>
                    <td className="py-3 px-4 text-[11px] text-[#171717]/60">
                      {new Date(rfq.created_at).toLocaleDateString()}
                    </td>
                    <td className="py-3 px-4 text-right">
                      <Link
                        to={`/rfqs/${rfq.id}`}
                        className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-[#F7F7F4] border border-[#171717]/20 text-[#171717] hover:border-[#171717] transition-all text-[11px] font-medium"
                      >
                        Inspect & Match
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
