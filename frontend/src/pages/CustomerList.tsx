import React, { useState, useEffect } from 'react';
import {
  Users,
  Search,
  Plus,
  Building2,
  Mail,
  Phone,
  MapPin,
  FileCheck
} from 'lucide-react';
import { api } from '../api/client';
import { Customer } from '../types';

export const CustomerList: React.FC = () => {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [newCust, setNewCust] = useState({
    company_name: '',
    contact_person: '',
    email: '',
    phone: '',
    billing_address: '',
    shipping_address: '',
    gstin: '',
    state: 'Maharashtra',
    state_code: '27',
  });

  useEffect(() => {
    fetchCustomers();
  }, []);

  const fetchCustomers = async (searchQuery?: string) => {
    setLoading(true);
    try {
      const data = await api.getCustomers(searchQuery);
      setCustomers(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    fetchCustomers(search);
  };

  const handleCreateCustomer = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.createCustomer(newCust);
      setShowModal(false);
      await fetchCustomers();
    } catch (err: any) {
      alert(`Error creating customer: ${err.message}`);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-16">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-[#171717]">
            Industrial Customer Directory
          </h1>
          <p className="text-xs text-[#171717]/60 mt-0.5">
            Verified B2B corporate buyers, state tax jurisdictions, and verified GSTIN compliance.
          </p>
        </div>

        <button
          onClick={() => setShowModal(true)}
          className="flex items-center gap-1.5 px-3 py-2 rounded-md bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90"
        >
          <Plus size={14} className="text-[#D6FF64]" />
          New Customer
        </button>
      </div>

      {/* Search */}
      <div className="bg-white p-3 rounded-lg border border-[#171717]/15">
        <form onSubmit={handleSearch} className="relative w-full">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[#171717]/40" />
          <input
            type="text"
            placeholder="Search customers by company name, contact person, or email..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/15 rounded focus:border-[#171717] outline-none"
          />
        </form>
      </div>

      {/* Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {loading ? (
          <div className="col-span-3 text-center py-12 text-xs text-[#171717]/60">
            Loading customers...
          </div>
        ) : customers.length === 0 ? (
          <div className="col-span-3 text-center py-12 text-xs text-[#171717]/60">
            No customer accounts found.
          </div>
        ) : (
          customers.map((c) => (
            <div
              key={c.id}
              className="p-5 rounded-lg border border-[#171717]/15 bg-white hover:border-[#171717] transition-all space-y-3 shadow-sm"
            >
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-bold text-sm text-[#171717]">{c.company_name}</h3>
                  <div className="text-[11px] text-[#171717]/60 flex items-center gap-1 mt-0.5">
                    <span>{c.contact_person || 'Procurement Office'}</span>
                  </div>
                </div>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono font-medium bg-[#171717]/5 text-[#171717]">
                  State: {c.state_code || '27'}
                </span>
              </div>

              <div className="space-y-1.5 text-xs border-t border-[#171717]/5 pt-2">
                <div className="flex items-center gap-2 text-[#171717]/70 font-mono text-[11px]">
                  <Mail size={12} className="text-[#171717]/50" />
                  <span>{c.email}</span>
                </div>
                {c.phone && (
                  <div className="flex items-center gap-2 text-[#171717]/70 text-[11px]">
                    <Phone size={12} className="text-[#171717]/50" />
                    <span>{c.phone}</span>
                  </div>
                )}
                <div className="flex items-center gap-2 text-[#171717]/70 font-mono text-[11px]">
                  <FileCheck size={12} className="text-[#171717]/50" />
                  <span>GSTIN: {c.gstin || 'Unregistered'}</span>
                </div>
                {c.billing_address && (
                  <div className="flex items-start gap-2 text-[#171717]/60 text-[10px] mt-1">
                    <MapPin size={12} className="text-[#171717]/50 flex-shrink-0 mt-0.5" />
                    <span className="line-clamp-2">{c.billing_address}</span>
                  </div>
                )}
              </div>
            </div>
          ))
        )}
      </div>

      {/* Modal: New Customer */}
      {showModal && (
        <div className="fixed inset-0 bg-[#171717]/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-lg border border-[#171717]/20 p-6 max-w-lg w-full space-y-4">
            <h2 className="text-sm font-bold text-[#171717]">Add New Corporate Customer</h2>
            <form onSubmit={handleCreateCustomer} className="space-y-3 text-xs">
              <div>
                <label className="text-[11px] font-medium block">Company Legal Name *</label>
                <input
                  type="text"
                  required
                  value={newCust.company_name}
                  onChange={(e) => setNewCust({ ...newCust, company_name: e.target.value })}
                  className="w-full px-2.5 py-1.5 bg-[#F7F7F4] border rounded"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-[11px] font-medium block">Contact Person</label>
                  <input
                    type="text"
                    value={newCust.contact_person}
                    onChange={(e) => setNewCust({ ...newCust, contact_person: e.target.value })}
                    className="w-full px-2.5 py-1.5 bg-[#F7F7F4] border rounded"
                  />
                </div>
                <div>
                  <label className="text-[11px] font-medium block">Email *</label>
                  <input
                    type="email"
                    required
                    value={newCust.email}
                    onChange={(e) => setNewCust({ ...newCust, email: e.target.value })}
                    className="w-full px-2.5 py-1.5 bg-[#F7F7F4] border rounded"
                  />
                </div>
                <div>
                  <label className="text-[11px] font-medium block">GSTIN</label>
                  <input
                    type="text"
                    value={newCust.gstin}
                    onChange={(e) => setNewCust({ ...newCust, gstin: e.target.value })}
                    className="w-full px-2.5 py-1.5 bg-[#F7F7F4] border rounded font-mono"
                  />
                </div>
                <div>
                  <label className="text-[11px] font-medium block">State (Place of Supply)</label>
                  <input
                    type="text"
                    value={newCust.state}
                    onChange={(e) => setNewCust({ ...newCust, state: e.target.value })}
                    className="w-full px-2.5 py-1.5 bg-[#F7F7F4] border rounded"
                  />
                </div>
              </div>
              <div>
                <label className="text-[11px] font-medium block">Billing & Delivery Address</label>
                <textarea
                  rows={2}
                  value={newCust.billing_address}
                  onChange={(e) => setNewCust({ ...newCust, billing_address: e.target.value })}
                  className="w-full px-2.5 py-1.5 bg-[#F7F7F4] border rounded"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2 border-t">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-3 py-1.5 rounded border text-xs"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold"
                >
                  Save Customer
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
