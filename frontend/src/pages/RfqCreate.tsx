import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  UploadCloud,
  Mail,
  FileSpreadsheet,
  CheckCircle,
  AlertCircle,
  Plus,
  Trash2,
  FileText,
  Sparkles
} from 'lucide-react';
import { api } from '../api/client';

export const RfqCreate: React.FC = () => {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState<'upload' | 'email' | 'manual'>('upload');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Method A: PDF Upload
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  // Method B: Email Text
  const [emailText, setEmailText] = useState('');
  const [customerEmail, setCustomerEmail] = useState('');

  // Method C: Manual Form
  const [companyName, setCompanyName] = useState('');
  const [customerName, setCustomerName] = useState('');
  const [custEmail, setCustEmail] = useState('');
  const [custPhone, setCustPhone] = useState('');
  const [deliveryLocation, setDeliveryLocation] = useState('');
  const [instructions, setInstructions] = useState('');
  const [manualItems, setManualItems] = useState<any[]>([
    {
      item_number: 1,
      requested_product_name: 'ISO 15552 Pneumatic Cylinder 50x100',
      requested_description: '50mm bore, 100mm stroke, double acting',
      quantity: 10,
      unit: 'PCS',
    },
    {
      item_number: 2,
      requested_product_name: '5/2 Way Solenoid Valve 24V DC',
      requested_description: '1/4" BSP port, single solenoid',
      quantity: 5,
      unit: 'PCS',
    },
  ]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (file.type !== 'application/pdf' && !file.name.endsWith('.pdf')) {
        setError('Only PDF documents are supported for document upload.');
        return;
      }
      setSelectedFile(file);
      setError(null);
    }
  };

  const handleUploadSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) {
      setError('Please select a PDF document to upload.');
      return;
    }
    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const rfq = await api.uploadRfqPdf(formData);
      navigate(`/rfqs/${rfq.id}`);
    } catch (err: any) {
      setError(err.message || 'Failed to extract and process RFQ PDF.');
    } finally {
      setLoading(false);
    }
  };

  const handleEmailSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!emailText.trim()) {
      setError('Please paste the email content.');
      return;
    }
    setLoading(true);
    setError(null);

    try {
      const rfq = await api.createRfqEmail({
        email_text: emailText,
        customer_email: customerEmail || undefined,
      });
      navigate(`/rfqs/${rfq.id}`);
    } catch (err: any) {
      setError(err.message || 'Failed to extract RFQ from email.');
    } finally {
      setLoading(false);
    }
  };

  const handleManualSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!companyName || !customerName || !custEmail) {
      setError('Company name, customer name, and email are required.');
      return;
    }
    setLoading(true);
    setError(null);

    try {
      const rfq = await api.createRfqManual({
        company_name: companyName,
        customer_name: customerName,
        customer_email: custEmail,
        customer_phone: custPhone,
        delivery_location: deliveryLocation,
        special_instructions: instructions,
        line_items: manualItems,
      });
      navigate(`/rfqs/${rfq.id}`);
    } catch (err: any) {
      setError(err.message || 'Failed to create manual RFQ.');
    } finally {
      setLoading(false);
    }
  };

  const loadSampleEmail = () => {
    setEmailText(
      `From: Rajesh Sharma <procurement@apexindustrial.com>\n` +
      `Subject: Formal RFQ - Cylinders, Valves and Pressure Sensors for Works Unit 2\n` +
      `Date: 19 November 2026\n\n` +
      `Dear Haverkie AI Sales Team,\n\n` +
      `Please provide your best quotation for the following industrial components required for our Chakan plant:\n\n` +
      `1. ISO 15552 Pneumatic Cylinder (50mm bore, 100mm stroke, double acting with magnetic ring) - Quantity: 10 PCS\n` +
      `2. 5/2 Way Solenoid Valve (24V DC coil, 1/4" BSP port, spring return) - Quantity: 5 PCS\n` +
      `3. Digital Pressure Sensor / Transmitter (0-10 Bar, 4-20mA output, G 1/4" male) - Quantity: 2 PCS\n\n` +
      `Delivery location: Works Unit 2, Chakan Industrial Area, Pune, Maharashtra.\n` +
      `Required within 15 days. Please include full GST and HSN breakdown.\n\n` +
      `Regards,\nRajesh Sharma\nHead of Procurement\nApex Industrial Machinery Ltd.`
    );
    setCustomerEmail('procurement@apexindustrial.com');
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-xl font-bold tracking-tight text-[#171717]">
          New Customer RFQ Ingestion
        </h1>
        <p className="text-xs text-[#171717]/60 mt-0.5">
          Extract technical specifications, customer requirements, and quantities using Google Gemini.
        </p>
      </div>

      {error && (
        <div className="p-3 rounded bg-red-50 border border-red-200 text-xs text-red-700 flex items-center gap-2">
          <AlertCircle size={15} />
          <span>{error}</span>
        </div>
      )}

      {/* Tabs */}
      <div className="flex border-b border-[#171717]/15 space-x-6 text-xs font-medium">
        <button
          onClick={() => setActiveTab('upload')}
          className={`pb-3 flex items-center gap-2 border-b-2 transition-colors ${
            activeTab === 'upload'
              ? 'border-[#171717] text-[#171717] font-semibold'
              : 'border-transparent text-[#171717]/60 hover:text-[#171717]'
          }`}
        >
          <UploadCloud size={16} />
          Method A: PDF Upload
        </button>
        <button
          onClick={() => setActiveTab('email')}
          className={`pb-3 flex items-center gap-2 border-b-2 transition-colors ${
            activeTab === 'email'
              ? 'border-[#171717] text-[#171717] font-semibold'
              : 'border-transparent text-[#171717]/60 hover:text-[#171717]'
          }`}
        >
          <Mail size={16} />
          Method B: Email Text Paste
        </button>
        <button
          onClick={() => setActiveTab('manual')}
          className={`pb-3 flex items-center gap-2 border-b-2 transition-colors ${
            activeTab === 'manual'
              ? 'border-[#171717] text-[#171717] font-semibold'
              : 'border-transparent text-[#171717]/60 hover:text-[#171717]'
          }`}
        >
          <FileSpreadsheet size={16} />
          Method C: Direct Manual Form
        </button>
      </div>

      {/* Tab 1: PDF Upload */}
      {activeTab === 'upload' && (
        <div className="bg-white p-8 rounded-lg border border-[#171717]/15">
          <form onSubmit={handleUploadSubmit} className="space-y-6">
            <div className="border-2 border-dashed border-[#171717]/20 rounded-lg p-10 text-center hover:border-[#171717] transition-colors bg-[#F7F7F4]/40">
              <UploadCloud size={40} className="mx-auto text-[#171717]/40 mb-3" />
              <label className="cursor-pointer">
                <span className="px-3 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90 transition-colors inline-block">
                  Choose RFQ PDF File
                </span>
                <input
                  type="file"
                  accept=".pdf,application/pdf"
                  onChange={handleFileChange}
                  className="hidden"
                />
              </label>
              <p className="text-[11px] text-[#171717]/50 mt-2">
                Accepts multi-page industrial PDFs (Up to 15MB, max 25 pages)
              </p>
              {selectedFile && (
                <div className="mt-4 p-2 bg-[#D6FF64]/30 rounded border border-[#171717]/20 inline-flex items-center gap-2 text-xs font-medium text-[#171717]">
                  <FileText size={14} />
                  <span>{selectedFile.name} ({(selectedFile.size / 1024).toFixed(1)} KB)</span>
                </div>
              )}
            </div>

            <div className="flex items-center justify-between pt-2">
              <span className="text-[11px] text-[#171717]/60">
                PyMuPDF handles text & vector parsing; Gemini extracts line items & specifications.
              </span>
              <button
                type="submit"
                disabled={loading || !selectedFile}
                className="px-5 py-2.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90 disabled:opacity-50 flex items-center gap-2"
              >
                {loading ? 'Analyzing with Gemini...' : 'Extract & Match Products'}
                <Sparkles size={14} className="text-[#D6FF64]" />
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Tab 2: Email Text */}
      {activeTab === 'email' && (
        <div className="bg-white p-6 rounded-lg border border-[#171717]/15">
          <form onSubmit={handleEmailSubmit} className="space-y-4">
            <div className="flex justify-between items-center">
              <label className="block text-xs font-medium text-[#171717]">
                Paste Customer RFQ Email Body
              </label>
              <button
                type="button"
                onClick={loadSampleEmail}
                className="text-[11px] font-semibold text-[#171717] underline hover:opacity-80 flex items-center gap-1"
              >
                <Sparkles size={12} className="text-[#D6FF64]" />
                Load Sample Demo Email
              </button>
            </div>

            <textarea
              rows={10}
              required
              value={emailText}
              onChange={(e) => setEmailText(e.target.value)}
              placeholder="Paste raw email text containing customer inquiries, requested products, quantities, and specifications..."
              className="w-full p-3 text-xs bg-[#F7F7F4] border border-[#171717]/20 rounded font-mono focus:border-[#171717] outline-none"
            />

            <div>
              <label className="block text-xs font-medium text-[#171717]">
                Customer Email Address (Optional, overrides extracted email)
              </label>
              <input
                type="email"
                value={customerEmail}
                onChange={(e) => setCustomerEmail(e.target.value)}
                placeholder="procurement@client.com"
                className="mt-1 block w-full px-3 py-2 text-xs bg-[#F7F7F4] border border-[#171717]/20 rounded focus:border-[#171717] outline-none"
              />
            </div>

            <button
              type="submit"
              disabled={loading || !emailText.trim()}
              className="w-full py-2.5 px-4 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90 disabled:opacity-50 flex items-center justify-center gap-2"
            >
              {loading ? 'Extracting with Gemini...' : 'Extract RFQ Information'}
              <Sparkles size={14} className="text-[#D6FF64]" />
            </button>
          </form>
        </div>
      )}

      {/* Tab 3: Direct Manual Form */}
      {activeTab === 'manual' && (
        <div className="bg-white p-6 rounded-lg border border-[#171717]/15">
          <form onSubmit={handleManualSubmit} className="space-y-5">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-medium text-[#171717]">Company Name *</label>
                <input
                  type="text"
                  required
                  value={companyName}
                  onChange={(e) => setCompanyName(e.target.value)}
                  placeholder="Apex Industrial Machinery Ltd."
                  className="mt-1 block w-full px-3 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/20 rounded"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-[#171717]">Contact Person *</label>
                <input
                  type="text"
                  required
                  value={customerName}
                  onChange={(e) => setCustomerName(e.target.value)}
                  placeholder="Rajesh Sharma"
                  className="mt-1 block w-full px-3 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/20 rounded"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-[#171717]">Customer Email *</label>
                <input
                  type="email"
                  required
                  value={custEmail}
                  onChange={(e) => setCustEmail(e.target.value)}
                  placeholder="procurement@apexindustrial.com"
                  className="mt-1 block w-full px-3 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/20 rounded"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-[#171717]">Phone / Mobile</label>
                <input
                  type="text"
                  value={custPhone}
                  onChange={(e) => setCustPhone(e.target.value)}
                  placeholder="+91 98200 12345"
                  className="mt-1 block w-full px-3 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/20 rounded"
                />
              </div>
              <div className="sm:col-span-2">
                <label className="block text-xs font-medium text-[#171717]">Delivery Location</label>
                <input
                  type="text"
                  value={deliveryLocation}
                  onChange={(e) => setDeliveryLocation(e.target.value)}
                  placeholder="Works Unit 2, Chakan Industrial Area, Pune, Maharashtra"
                  className="mt-1 block w-full px-3 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/20 rounded"
                />
              </div>
            </div>

            {/* Line items table */}
            <div className="pt-2">
              <label className="block text-xs font-semibold text-[#171717] mb-2">
                Requested Products & Line Items
              </label>
              <div className="space-y-2">
                {manualItems.map((item, idx) => (
                  <div key={idx} className="flex gap-2 items-center bg-[#F7F7F4] p-2.5 rounded border border-[#171717]/10">
                    <span className="text-[11px] font-bold w-6 text-center">{idx + 1}</span>
                    <input
                      type="text"
                      placeholder="Product Name"
                      value={item.requested_product_name}
                      onChange={(e) => {
                        const copy = [...manualItems];
                        copy[idx].requested_product_name = e.target.value;
                        setManualItems(copy);
                      }}
                      className="flex-1 px-2 py-1 text-xs bg-white border border-[#171717]/20 rounded"
                    />
                    <input
                      type="number"
                      placeholder="Qty"
                      value={item.quantity}
                      onChange={(e) => {
                        const copy = [...manualItems];
                        copy[idx].quantity = Number(e.target.value);
                        setManualItems(copy);
                      }}
                      className="w-20 px-2 py-1 text-xs bg-white border border-[#171717]/20 rounded text-right"
                    />
                    <input
                      type="text"
                      placeholder="UOM"
                      value={item.unit}
                      onChange={(e) => {
                        const copy = [...manualItems];
                        copy[idx].unit = e.target.value;
                        setManualItems(copy);
                      }}
                      className="w-16 px-2 py-1 text-xs bg-white border border-[#171717]/20 rounded text-center"
                    />
                    <button
                      type="button"
                      onClick={() => setManualItems(manualItems.filter((_, i) => i !== idx))}
                      className="p-1 text-red-500 hover:text-red-700"
                    >
                      <Trash2 size={14} />
                    </button>
                  </div>
                ))}
              </div>
              <button
                type="button"
                onClick={() =>
                  setManualItems([
                    ...manualItems,
                    {
                      item_number: manualItems.length + 1,
                      requested_product_name: '',
                      quantity: 1,
                      unit: 'PCS',
                    },
                  ])
                }
                className="mt-2 text-xs font-medium text-[#171717] flex items-center gap-1 hover:underline"
              >
                <Plus size={13} />
                Add Line Item
              </button>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90 disabled:opacity-50"
            >
              {loading ? 'Creating and Matching...' : 'Save and Match Catalogue Products'}
            </button>
          </form>
        </div>
      )}
    </div>
  );
};
