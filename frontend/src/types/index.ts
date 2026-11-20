export interface User {
  id: string;
  organization_id: string;
  email: string;
  full_name: string;
  role: 'admin' | 'sales_user';
  is_active: boolean;
  created_at: string;
}

export interface Organization {
  id: string;
  name: string;
  slug: string;
  logo_url?: string;
  business_address?: string;
  gstin?: string;
  phone?: string;
  email?: string;
  website?: string;
  state?: string;
  state_code?: string;
  default_quotation_terms?: string;
  quotation_number_prefix: string;
  quotation_next_number: number;
}

export interface Customer {
  id: string;
  organization_id: string;
  company_name: string;
  contact_person?: string;
  email: string;
  phone?: string;
  billing_address?: string;
  shipping_address?: string;
  gstin?: string;
  state?: string;
  state_code?: string;
  created_at: string;
}

export interface Product {
  id: string;
  organization_id: string;
  sku: string;
  name: string;
  category: string;
  description?: string;
  technical_specifications: Record<string, any>;
  unit_of_measurement: string;
  base_selling_price: number | string;
  currency: string;
  hsn_code?: string;
  tax_rate_percent: number | string;
  stock_status: 'in_stock' | 'low_stock' | 'out_of_stock';
  stock_quantity: number;
  lead_time_days: number;
  is_active: boolean;
  is_demo_data: boolean;
}

export interface ProductMatch {
  id: string;
  rfq_line_item_id: string;
  product_id?: string;
  match_type: 'exact_match' | 'possible_equivalent' | 'no_suitable_match' | 'requires_clarification';
  confidence_score: number;
  compatibility_notes?: string;
  missing_specifications: string[];
  suggested_substitute?: string;
  is_selected: boolean;
  is_manually_overridden: boolean;
  product_name?: string;
  product_sku?: string;
  product_price?: number;
}

export interface RFQLineItem {
  id: string;
  rfq_id: string;
  item_number: number;
  requested_product_name: string;
  requested_description?: string;
  specifications: Record<string, any>;
  quantity: number;
  unit: string;
  delivery_location?: string;
  requested_delivery_date?: string;
  extraction_confidence: number;
  confidence_notes?: string;
  source_page_ref?: string;
  review_status: 'pending' | 'reviewed' | 'edited';
  matches: ProductMatch[];
}

export interface RFQDocument {
  id: string;
  file_name: string;
  file_size_bytes: number;
  mime_type: string;
  page_count: number;
  created_at: string;
}

export interface RFQ {
  id: string;
  organization_id: string;
  customer_id?: string;
  rfq_number: string;
  customer_name: string;
  company_name: string;
  customer_email: string;
  customer_phone?: string;
  enquiry_date?: string;
  delivery_location?: string;
  requested_delivery_date?: string;
  special_instructions?: string;
  raw_text?: string;
  source_channel: 'pdf_upload' | 'email_text' | 'manual_form';
  status: 'new' | 'extracting' | 'extracted' | 'matching' | 'matched' | 'quoting' | 'quoted' | 'closed';
  missing_information: string[];
  extraction_metadata: Record<string, any>;
  documents: RFQDocument[];
  line_items: RFQLineItem[];
  created_at: string;
  updated_at: string;
}

export interface QuotationLineItem {
  id: string;
  quotation_id: string;
  product_id?: string;
  rfq_line_item_id?: string;
  line_number: number;
  item_name: string;
  description?: string;
  specifications: Record<string, any>;
  hsn_code?: string;
  quantity: number;
  unit: string;
  unit_price: number;
  discount_percent: number;
  line_subtotal: number;
  line_discount: number;
  taxable_amount: number;
  tax_rate_percent: number;
  cgst_rate: number;
  cgst_amount: number;
  sgst_rate: number;
  sgst_amount: number;
  igst_rate: number;
  igst_amount: number;
  line_total: number;
}

export interface QuotationRevision {
  id: string;
  quotation_id: string;
  revision_number: number;
  total_amount: number;
  change_summary: string;
  created_at: string;
}

export interface Quotation {
  id: string;
  organization_id: string;
  rfq_id?: string;
  customer_id: string;
  customer?: Customer;
  quotation_number: string;
  status: 'draft' | 'pending_approval' | 'approved' | 'sent' | 'accepted' | 'rejected' | 'expired';
  current_revision_number: number;
  currency: string;
  subtotal_amount: number;
  discount_amount: number;
  taxable_amount: number;
  cgst_amount: number;
  sgst_amount: number;
  igst_amount: number;
  total_tax_amount: number;
  shipping_amount: number;
  grand_total_amount: number;
  place_of_supply: string;
  is_interstate: boolean;
  payment_terms: string;
  delivery_terms: string;
  validity_days: number;
  valid_until_date?: string;
  internal_notes?: string;
  customer_notes?: string;
  approved_by_id?: string;
  approved_at?: string;
  rejection_reason?: string;
  line_items: QuotationLineItem[];
  revisions: QuotationRevision[];
  created_at: string;
}

export interface FollowUp {
  id: string;
  quotation_id: string;
  organization_id: string;
  assigned_to_id?: string;
  scheduled_date: string;
  status: 'pending' | 'completed' | 'overdue' | 'cancelled';
  title: string;
  notes?: string;
  customer_response?: string;
  outcome_notes?: string;
  completed_at?: string;
  created_at: string;
}

export interface DashboardMetrics {
  total_rfqs: number;
  rfqs_awaiting_review: number;
  draft_quotations: number;
  quotations_pending_approval: number;
  quotations_sent: number;
  accepted_quotations: number;
  rejected_expired_quotations: number;
  total_quoted_value: number;
  average_processing_time_hours: number;
  monthly_trends: { month: string; count: number; total_value: number }[];
  recent_activity: {
    id: string;
    entity_type: string;
    entity_id: string;
    title: string;
    subtitle: string;
    timestamp: string;
    status?: string;
  }[];
}
