import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  FileText,
  Mail,
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  Sparkles,
  ChevronRight,
  Send,
  MessageSquare,
  RefreshCw,
  Building2,
  Calendar,
  MapPin,
  Clock,
  ArrowRight
} from 'lucide-react';
import { api } from '../api/client';
import { RFQ, ProductMatch, RFQLineItem } from '../types';

export const RfqDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [rfq, setRfq] = useState<RFQ | null>(null);
  const [loading, setLoading] = useState(true);
  const [matching, setMatching] = useState(false);
  const [creatingQuote, setCreatingQuote] = useState(false);

  // Assistant Chat State
  const [chatOpen, setChatOpen] = useState(true);
  const [chatMessages, setChatMessages] = useState<
    { sender: 'user' | 'ai'; text: string; facts?: string[]; suggestions?: string[] }[]
  >([
    {
      sender: 'ai',
      text: 'Hello! I am your RFQFlow Assistant. I can analyze requested technical specifications, check catalogue compatibility, or draft customer inquiries for this RFQ.',
      suggestions: [
        'What products did the customer request?',
        'Which specifications are missing?',
        'Summarize the customer requirements',
      ],
    },
  ]);
  const [inputMsg, setInputMsg] = useState('');
  const [chatLoading, setChatLoading] = useState(false);

  useEffect(() => {
    if (id) {
      fetchRfq();
    }
  }, [id]);

  const fetchRfq = async () => {
    if (!id) return;
    setLoading(true);
    try {
      const data = await api.getRfq(id);
      setRfq(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectMatch = async (matchId: string) => {
    if (!id) return;
    try {
      await api.selectProductMatch(id, matchId);
      await fetchRfq();
    } catch (err) {
      console.error(err);
    }
  };

  const handleRematch = async () => {
    if (!id) return;
    setMatching(true);
    try {
      await api.rematchRfq(id);
      await fetchRfq();
    } catch (err) {
      console.error(err);
    } finally {
      setMatching(false);
    }
  };

  const handleBuildQuotation = async () => {
    if (!id) return;
    setCreatingQuote(true);
    try {
      const quotation = await api.createQuotationFromRfq(id);
      navigate(`/quotations/${quotation.id}`);
    } catch (err: any) {
      alert(`Error building quotation: ${err.message}`);
    } finally {
      setCreatingQuote(false);
    }
  };

  const handleSendMessage = async (msgToSend?: string) => {
    const text = msgToSend || inputMsg;
    if (!text.trim() || !id) return;

    const userMessage = { sender: 'user' as const, text };
    setChatMessages((prev) => [...prev, userMessage]);
    setInputMsg('');
    setChatLoading(true);

    try {
      const res = await api.askRfqChat(id, text);
      setChatMessages((prev) => [
        ...prev,
        {
          sender: 'ai',
          text: res.answer,
          facts: res.facts_referenced,
          suggestions: res.suggestions,
        },
      ]);
    } catch (err) {
      setChatMessages((prev) => [
        ...prev,
        { sender: 'ai', text: 'Sorry, I encountered an error answering your inquiry.' },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  if (loading || !rfq) {
    return (
      <div className="flex items-center justify-center h-64 text-xs text-[#171717]/60">
        Loading RFQ Workspace...
      </div>
    );
  }

  const getMatchBadge = (type: string) => {
    switch (type) {
      case 'exact_match':
        return (
          <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-green-800 bg-green-100 px-1.5 py-0.5 rounded">
            <CheckCircle2 size={10} /> Exact Match
          </span>
        );
      case 'possible_equivalent':
        return (
          <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-amber-800 bg-amber-100 px-1.5 py-0.5 rounded">
            <AlertTriangle size={10} /> Equivalent
          </span>
        );
      case 'requires_clarification':
        return (
          <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-purple-800 bg-purple-100 px-1.5 py-0.5 rounded">
            <HelpCircle size={10} /> Needs Clarification
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-red-800 bg-red-100 px-1.5 py-0.5 rounded">
            No Direct Match
          </span>
        );
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-16">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-[#171717]/10 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono font-bold text-[#171717] px-2 py-0.5 bg-[#D6FF64] rounded">
              {rfq.rfq_number}
            </span>
            <span className="text-xs text-[#171717]/50">•</span>
            <span className="text-xs text-[#171717]/70 font-medium">Status: {rfq.status.toUpperCase()}</span>
          </div>
          <h1 className="text-xl font-bold tracking-tight text-[#171717] mt-1">
            {rfq.company_name} — RFQ Technical Specification Review
          </h1>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleRematch}
            disabled={matching}
            className="flex items-center gap-1.5 px-3 py-2 rounded border border-[#171717]/20 bg-white text-xs font-medium text-[#171717] hover:border-[#171717] disabled:opacity-50"
          >
            <RefreshCw size={13} className={matching ? 'animate-spin' : ''} />
            Re-run Match
          </button>

          <button
            onClick={handleBuildQuotation}
            disabled={creatingQuote}
            className="flex items-center gap-1.5 px-4 py-2 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90 active:bg-[#171717] shadow-sm disabled:opacity-50"
          >
            {creatingQuote ? 'Building Draft...' : 'Generate Quotation'}
            <ArrowRight size={14} className="text-[#D6FF64]" />
          </button>
        </div>
      </div>

      {/* Main Split Layout: Left (Original & Extracted Info) vs Right (AI Matching & Builder) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* LEFT COLUMN: Original Input & Extracted Line Items (5 cols) */}
        <div className="lg:col-span-5 space-y-5">
          {/* Customer Metadata Card */}
          <div className="bg-white p-5 rounded-lg border border-[#171717]/15">
            <h2 className="text-xs font-bold uppercase tracking-wider text-[#171717]/70 mb-3 flex items-center gap-1.5">
              <Building2 size={14} />
              Customer & Ingestion Profile
            </h2>
            <div className="space-y-2 text-xs">
              <div className="flex justify-between border-b border-[#171717]/5 pb-1.5">
                <span className="text-[#171717]/60">Company:</span>
                <span className="font-semibold text-[#171717]">{rfq.company_name}</span>
              </div>
              <div className="flex justify-between border-b border-[#171717]/5 pb-1.5">
                <span className="text-[#171717]/60">Contact Person:</span>
                <span className="font-medium text-[#171717]">{rfq.customer_name}</span>
              </div>
              <div className="flex justify-between border-b border-[#171717]/5 pb-1.5">
                <span className="text-[#171717]/60">Email:</span>
                <span className="font-mono text-[#171717]">{rfq.customer_email}</span>
              </div>
              {rfq.customer_phone && (
                <div className="flex justify-between border-b border-[#171717]/5 pb-1.5">
                  <span className="text-[#171717]/60">Phone:</span>
                  <span className="text-[#171717]">{rfq.customer_phone}</span>
                </div>
              )}
              {rfq.delivery_location && (
                <div className="flex justify-between border-b border-[#171717]/5 pb-1.5">
                  <span className="text-[#171717]/60">Delivery Location:</span>
                  <span className="text-[#171717] text-right max-w-xs">{rfq.delivery_location}</span>
                </div>
              )}
              <div className="flex justify-between pt-1">
                <span className="text-[#171717]/60">Source Ingestion:</span>
                <span className="capitalize font-medium text-[#171717]">
                  {rfq.source_channel.replace('_', ' ')}
                </span>
              </div>
            </div>
          </div>

          {/* Original Document / Raw Text Preview */}
          <div className="bg-white p-5 rounded-lg border border-[#171717]/15">
            <h2 className="text-xs font-bold uppercase tracking-wider text-[#171717]/70 mb-2 flex items-center justify-between">
              <span className="flex items-center gap-1.5">
                <FileText size={14} />
                Original Document Text Content
              </span>
              <span className="text-[10px] font-normal text-[#171717]/50">
                Untrusted Source Input
              </span>
            </h2>
            <div className="p-3 bg-[#F7F7F4] border border-[#171717]/10 rounded font-mono text-[11px] leading-relaxed max-h-56 overflow-y-auto text-[#171717]/80 whitespace-pre-wrap">
              {rfq.raw_text || 'No raw text attached to this inquiry.'}
            </div>
          </div>

          {/* Missing Information Alerts */}
          {rfq.missing_information && rfq.missing_information.length > 0 && (
            <div className="bg-amber-50/70 p-4 rounded-lg border border-amber-200">
              <div className="flex items-center gap-2 text-xs font-semibold text-amber-900 mb-2">
                <AlertTriangle size={15} />
                <span>Identified Missing Specifications</span>
              </div>
              <ul className="list-disc list-inside space-y-1 text-[11px] text-amber-800">
                {rfq.missing_information.map((info, idx) => (
                  <li key={idx}>{info}</li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* RIGHT COLUMN: AI Product Matching & Candidate Selection (7 cols) */}
        <div className="lg:col-span-7 space-y-5">
          <div className="bg-white p-6 rounded-lg border border-[#171717]/15">
            <div className="flex items-center justify-between mb-4 pb-2 border-b border-[#171717]/10">
              <div>
                <h2 className="text-xs font-bold uppercase tracking-wider text-[#171717] flex items-center gap-1.5">
                  <Sparkles size={14} className="text-[#171717]" />
                  Extracted RFQ Line Items & Verified Catalogue Matches
                </h2>
                <p className="text-[11px] text-[#171717]/60 mt-0.5">
                  Salesperson may override AI match or choose functional equivalents prior to quotation pricing.
                </p>
              </div>
              <span className="text-xs font-bold px-2 py-0.5 rounded bg-[#171717]/5 text-[#171717]">
                {rfq.line_items.length} Line Items
              </span>
            </div>

            {/* Line Items List */}
            <div className="space-y-6">
              {rfq.line_items.map((item, idx) => {
                const selectedMatch = item.matches.find((m) => m.is_selected);
                return (
                  <div
                    key={item.id}
                    className="p-4 rounded-lg border border-[#171717]/15 bg-[#F7F7F4]/30 space-y-3"
                  >
                    {/* Item Header */}
                    <div className="flex items-start justify-between">
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="w-5 h-5 rounded-full bg-[#171717] text-[#F7F7F4] flex items-center justify-center font-bold text-[10px]">
                            {item.item_number}
                          </span>
                          <span className="font-semibold text-xs text-[#171717]">
                            {item.requested_product_name}
                          </span>
                        </div>
                        {item.requested_description && (
                          <p className="text-[11px] text-[#171717]/60 mt-1 pl-7">
                            {item.requested_description}
                          </p>
                        )}
                      </div>

                      <div className="text-right">
                        <span className="font-mono font-bold text-xs text-[#171717]">
                          {item.quantity} {item.unit}
                        </span>
                        <div className="text-[10px] text-[#171717]/50 mt-0.5">
                          Confidence: {(Number(item.extraction_confidence) * 100).toFixed(0)}%
                        </div>
                      </div>
                    </div>

                    {/* Matched Catalogue Product Candidates */}
                    <div className="pt-2 pl-7 space-y-2">
                      <div className="text-[10px] uppercase font-semibold text-[#171717]/60 tracking-wider">
                        Catalogue Candidate Matches:
                      </div>

                      {item.matches.length === 0 ? (
                        <div className="p-3 rounded bg-white border border-dashed border-[#171717]/20 text-[11px] text-[#171717]/60">
                          No candidate products matched yet. Click 'Re-run Match' to evaluate catalogue.
                        </div>
                      ) : (
                        item.matches.map((match) => (
                          <div
                            key={match.id}
                            onClick={() => handleSelectMatch(match.id)}
                            className={`p-3 rounded border cursor-pointer transition-all ${
                              match.is_selected
                                ? 'bg-white border-[#171717] ring-1 ring-[#171717]'
                                : 'bg-white/80 border-[#171717]/10 hover:border-[#171717]/40'
                            }`}
                          >
                            <div className="flex items-center justify-between">
                              <div className="flex items-center gap-2">
                                <input
                                  type="radio"
                                  checked={match.is_selected}
                                  onChange={() => handleSelectMatch(match.id)}
                                  className="accent-[#171717]"
                                />
                                <div>
                                  <span className="font-semibold text-xs text-[#171717]">
                                    {match.product_name || match.product_sku}
                                  </span>
                                  <span className="font-mono text-[10px] text-[#171717]/50 ml-2">
                                    SKU: {match.product_sku}
                                  </span>
                                </div>
                              </div>

                              <div className="flex items-center gap-2">
                                {getMatchBadge(match.match_type)}
                                {match.product_price && (
                                  <span className="font-mono font-semibold text-xs text-[#171717]">
                                    ₹{Number(match.product_price).toLocaleString('en-IN')}
                                  </span>
                                )}
                              </div>
                            </div>

                            {match.compatibility_notes && (
                              <p className="text-[11px] text-[#171717]/70 mt-1 pl-5">
                                {match.compatibility_notes}
                              </p>
                            )}
                          </div>
                        ))
                      )}
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Bottom Proceed to Quotation CTA */}
            <div className="mt-6 pt-4 border-t border-[#171717]/10 flex items-center justify-between">
              <div className="text-xs text-[#171717]/60">
                All selected lines will be transferred directly to the quotation pricing engine.
              </div>
              <button
                onClick={handleBuildQuotation}
                disabled={creatingQuote}
                className="px-5 py-2.5 rounded bg-[#D6FF64] text-[#171717] text-xs font-bold hover:bg-[#D6FF64]/90 transition-all flex items-center gap-2 disabled:opacity-50"
              >
                {creatingQuote ? 'Calculating Pricing...' : 'Build Official Quotation'}
                <ArrowRight size={14} />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Embedded Contextual AI Assistant Panel (Collapsible) */}
      <div className="bg-white rounded-lg border border-[#171717]/15 overflow-hidden shadow-sm">
        <div
          onClick={() => setChatOpen(!chatOpen)}
          className="p-4 bg-[#171717] text-[#F7F7F4] flex items-center justify-between cursor-pointer select-none"
        >
          <div className="flex items-center gap-2 text-xs font-semibold">
            <Sparkles size={15} className="text-[#D6FF64]" />
            <span>RFQFlow Contextual AI Assistant</span>
            <span className="text-[11px] font-normal text-[#F7F7F4]/60">
              (Answers strictly using stored RFQ specs & catalogue data)
            </span>
          </div>
          <span className="text-[11px] text-[#D6FF64] underline">
            {chatOpen ? 'Collapse' : 'Expand Assistant'}
          </span>
        </div>

        {chatOpen && (
          <div className="p-5 space-y-4">
            <div className="max-h-60 overflow-y-auto space-y-3 pr-2">
              {chatMessages.map((msg, i) => (
                <div
                  key={i}
                  className={`flex flex-col ${
                    msg.sender === 'user' ? 'items-end' : 'items-start'
                  }`}
                >
                  <div
                    className={`max-w-2xl p-3 rounded-lg text-xs ${
                      msg.sender === 'user'
                        ? 'bg-[#171717] text-[#F7F7F4]'
                        : 'bg-[#F7F7F4] text-[#171717] border border-[#171717]/10'
                    }`}
                  >
                    <div className="whitespace-pre-line">{msg.text}</div>
                    {msg.facts && msg.facts.length > 0 && (
                      <div className="mt-2 pt-1 border-t border-[#171717]/10 text-[10px] text-[#171717]/60">
                        <strong>Source Facts:</strong> {msg.facts.join(', ')}
                      </div>
                    )}
                  </div>

                  {msg.suggestions && msg.suggestions.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 mt-2">
                      {msg.suggestions.map((sug, sIdx) => (
                        <button
                          key={sIdx}
                          onClick={() => handleSendMessage(sug)}
                          className="px-2.5 py-1 rounded bg-[#F7F7F4] border border-[#171717]/20 text-[10px] text-[#171717] hover:border-[#171717] transition-all"
                        >
                          {sug}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              ))}
              {chatLoading && (
                <div className="text-xs text-[#171717]/50 italic">
                  RFQFlow AI is analyzing RFQ data...
                </div>
              )}
            </div>

            <div className="flex gap-2 pt-2 border-t border-[#171717]/10">
              <input
                type="text"
                placeholder="Ask questions about requested items, missing specs, or quotation numbers..."
                value={inputMsg}
                onChange={(e) => setInputMsg(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') handleSendMessage();
                }}
                className="flex-1 px-3 py-2 text-xs bg-[#F7F7F4] border border-[#171717]/15 rounded outline-none focus:border-[#171717]"
              />
              <button
                onClick={() => handleSendMessage()}
                disabled={chatLoading || !inputMsg.trim()}
                className="px-4 py-2 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90 disabled:opacity-50 flex items-center gap-1.5"
              >
                <span>Send</span>
                <Send size={12} className="text-[#D6FF64]" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
