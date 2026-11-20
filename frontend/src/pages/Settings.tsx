import React, { useState, useEffect } from 'react';
import {
  Building2,
  FileCheck,
  Save,
  CheckCircle2,
  AlertCircle,
  Hash,
  MapPin,
  Mail,
  Phone
} from 'lucide-react';
import { api } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { Organization } from '../types';

export const Settings: React.FC = () => {
  const { isAdmin } = useAuth();
  const [org, setOrg] = useState<Organization | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<{ text: string; type: 'success' | 'error' } | null>(null);

  useEffect(() => {
    fetchOrg();
  }, []);

  const fetchOrg = async () => {
    setLoading(true);
    try {
      const data = await api.getOrganization();
      setOrg(data);
    } catch (err: any) {
      setMessage({ text: err.message, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!org) return;
    setSaving(true);
    setMessage(null);

    try {
      const updated = await api.updateOrganization({
        name: org.name,
        business_address: org.business_address,
        gstin: org.gstin,
        phone: org.phone,
        email: org.email,
        website: org.website,
        state: org.state,
        state_code: org.state_code,
        default_quotation_terms: org.default_quotation_terms,
        quotation_number_prefix: org.quotation_number_prefix,
      });
      setOrg(updated);
      setMessage({ text: 'Organization settings updated successfully.', type: 'success' });
    } catch (err: any) {
      setMessage({ text: err.message, type: 'error' });
    } finally {
      setSaving(false);
    }
  };

  if (loading || !org) {
    return (
      <div className="flex items-center justify-center h-64 text-xs text-[#171717]/60">
        Loading organization settings...
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-4xl mx-auto pb-16">
      <div>
        <h1 className="text-xl font-bold tracking-tight text-[#171717]">
          Organization & Commercial Settings
        </h1>
        <p className="text-xs text-[#171717]/60 mt-0.5">
          Configure corporate legal identity, GSTIN registration, quotation prefix, and default terms.
        </p>
      </div>

      {message && (
        <div
          className={`p-3 rounded text-xs flex items-center gap-2 ${
            message.type === 'success'
              ? 'bg-[#D6FF64]/40 border border-[#171717]/20 text-[#171717]'
              : 'bg-red-50 border border-red-200 text-red-700'
          }`}
        >
          {message.type === 'success' ? <CheckCircle2 size={14} /> : <AlertCircle size={14} />}
          <span>{message.text}</span>
        </div>
      )}

      <form onSubmit={handleSave} className="bg-white p-6 rounded-lg border border-[#171717]/15 space-y-6">
        {/* Section 1: Legal Profile */}
        <div>
          <h2 className="text-xs font-bold uppercase tracking-wider text-[#171717] mb-3 flex items-center gap-1.5">
            <Building2 size={14} /> Legal Company Information
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div className="sm:col-span-2">
              <label className="text-[11px] font-medium block">Organization Registered Name *</label>
              <input
                type="text"
                required
                disabled={!isAdmin}
                value={org.name}
                onChange={(e) => setOrg({ ...org, name: e.target.value })}
                className="mt-1 w-full px-3 py-1.5 bg-[#F7F7F4] border border-[#171717]/20 rounded"
              />
            </div>
            <div>
              <label className="text-[11px] font-medium block">Corporate GSTIN (Supplier) *</label>
              <input
                type="text"
                required
                disabled={!isAdmin}
                value={org.gstin || ''}
                onChange={(e) => setOrg({ ...org, gstin: e.target.value })}
                className="mt-1 w-full px-3 py-1.5 bg-[#F7F7F4] border border-[#171717]/20 rounded font-mono"
              />
            </div>
            <div>
              <label className="text-[11px] font-medium block">Registered State Code (e.g., 27)</label>
              <input
                type="text"
                disabled={!isAdmin}
                value={org.state_code || ''}
                onChange={(e) => setOrg({ ...org, state_code: e.target.value })}
                className="mt-1 w-full px-3 py-1.5 bg-[#F7F7F4] border border-[#171717]/20 rounded font-mono"
              />
            </div>
            <div className="sm:col-span-2">
              <label className="text-[11px] font-medium block">Factory / Registered Business Address</label>
              <textarea
                rows={2}
                disabled={!isAdmin}
                value={org.business_address || ''}
                onChange={(e) => setOrg({ ...org, business_address: e.target.value })}
                className="mt-1 w-full p-2 bg-[#F7F7F4] border border-[#171717]/20 rounded"
              />
            </div>
            <div>
              <label className="text-[11px] font-medium block">Official Contact Email</label>
              <input
                type="email"
                disabled={!isAdmin}
                value={org.email || ''}
                onChange={(e) => setOrg({ ...org, email: e.target.value })}
                className="mt-1 w-full px-3 py-1.5 bg-[#F7F7F4] border border-[#171717]/20 rounded font-mono"
              />
            </div>
            <div>
              <label className="text-[11px] font-medium block">Support Phone Number</label>
              <input
                type="text"
                disabled={!isAdmin}
                value={org.phone || ''}
                onChange={(e) => setOrg({ ...org, phone: e.target.value })}
                className="mt-1 w-full px-3 py-1.5 bg-[#F7F7F4] border border-[#171717]/20 rounded"
              />
            </div>
          </div>
        </div>

        {/* Section 2: Quotation Numbering & Terms */}
        <div className="pt-4 border-t border-[#171717]/10">
          <h2 className="text-xs font-bold uppercase tracking-wider text-[#171717] mb-3 flex items-center gap-1.5">
            <Hash size={14} /> Quotation Numbering & Standard Commercial Terms
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div>
              <label className="text-[11px] font-medium block">Quotation Number Prefix</label>
              <input
                type="text"
                disabled={!isAdmin}
                value={org.quotation_number_prefix}
                onChange={(e) => setOrg({ ...org, quotation_number_prefix: e.target.value })}
                className="mt-1 w-full px-3 py-1.5 bg-[#F7F7F4] border border-[#171717]/20 rounded font-mono"
              />
              <span className="text-[10px] text-[#171717]/50 mt-1 block">
                Next quotation will be formatted as: {org.quotation_number_prefix}{org.quotation_next_number}
              </span>
            </div>
            <div className="sm:col-span-2">
              <label className="text-[11px] font-medium block">Default Quotation Terms & Conditions</label>
              <textarea
                rows={5}
                disabled={!isAdmin}
                value={org.default_quotation_terms || ''}
                onChange={(e) => setOrg({ ...org, default_quotation_terms: e.target.value })}
                className="mt-1 w-full p-2 bg-[#F7F7F4] border border-[#171717]/20 rounded font-mono text-[11px]"
              />
            </div>
          </div>
        </div>

        {isAdmin && (
          <div className="pt-4 border-t border-[#171717]/10 flex justify-end">
            <button
              type="submit"
              disabled={saving}
              className="flex items-center gap-1.5 px-5 py-2.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90 disabled:opacity-50"
            >
              <Save size={13} className="text-[#D6FF64]" />
              {saving ? 'Saving...' : 'Save Settings'}
            </button>
          </div>
        )}
      </form>
    </div>
  );
};
