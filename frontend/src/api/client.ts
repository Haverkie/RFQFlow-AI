const BASE_URL = '/api/v1';

export function getAuthToken(): string | null {
  return localStorage.getItem('rfqflow_token');
}

export function setAuthToken(token: string) {
  localStorage.setItem('rfqflow_token', token);
}

export function clearAuthToken() {
  localStorage.removeItem('rfqflow_token');
}

export async function apiRequest<T = any>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getAuthToken();
  const headers = new Headers(options.headers || {});

  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  // Do not set Content-Type if sending FormData
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const response = await fetch(`${BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (response.status === 401) {
    clearAuthToken();
    if (!window.location.pathname.includes('/login')) {
      window.location.href = '/login';
    }
  }

  if (!response.ok) {
    let errorDetail = 'An error occurred';
    try {
      const errJson = await response.json();
      errorDetail = errJson.detail || errJson.message || errorDetail;
    } catch {
      errorDetail = await response.text();
    }
    throw new Error(errorDetail);
  }

  const contentType = response.headers.get('content-type');
  if (contentType && contentType.includes('application/json')) {
    return response.json();
  }
  return response.text() as any;
}

function toQueryString(params?: Record<string, any>): string {
  if (!params) return '';
  const cleanParams: Record<string, string> = {};
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '') {
      cleanParams[k] = String(v);
    }
  });
  const q = new URLSearchParams(cleanParams).toString();
  return q ? `?${q}` : '';
}

export const api = {
  // Auth
  login: (credentials: { email: string; password: string }) =>
    apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify(credentials),
    }),
  getMe: () => apiRequest('/auth/me'),
  logout: () => apiRequest('/auth/logout', { method: 'POST' }),

  // Dashboard
  getDashboardMetrics: (days?: number) =>
    apiRequest(`/dashboard/metrics${days ? `?days=${days}` : ''}`),

  // RFQs
  getRfqs: (params?: { status?: string; search?: string }) => {
    return apiRequest(`/rfqs${toQueryString(params)}`);
  },
  getRfq: (id: string) => apiRequest(`/rfqs/${id}`),
  createRfqManual: (data: any) =>
    apiRequest('/rfqs', { method: 'POST', body: JSON.stringify(data) }),
  createRfqEmail: (data: { email_text: string; customer_email?: string }) =>
    apiRequest('/rfqs/email', { method: 'POST', body: JSON.stringify(data) }),
  uploadRfqPdf: (formData: FormData) =>
    apiRequest('/rfqs/upload', { method: 'POST', body: formData }),
  updateRfqLineItem: (rfqId: string, itemId: string, data: any) =>
    apiRequest(`/rfqs/${rfqId}/line-items/${itemId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  selectProductMatch: (rfqId: string, matchId: string) =>
    apiRequest(`/rfqs/${rfqId}/matches/${matchId}/select`, { method: 'POST' }),
  rematchRfq: (rfqId: string) =>
    apiRequest(`/rfqs/${rfqId}/match`, { method: 'POST' }),

  // Quotations
  getQuotations: (params?: { status?: string; customer_id?: string }) => {
    return apiRequest(`/quotations${toQueryString(params)}`);
  },
  getQuotation: (id: string) => apiRequest(`/quotations/${id}`),
  createQuotation: (data: any) =>
    apiRequest('/quotations', { method: 'POST', body: JSON.stringify(data) }),
  createQuotationFromRfq: (rfqId: string) =>
    apiRequest(`/quotations/from-rfq/${rfqId}`, { method: 'POST' }),
  updateQuotation: (id: string, data: any) =>
    apiRequest(`/quotations/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  submitQuotationForApproval: (id: string) =>
    apiRequest(`/quotations/${id}/submit`, { method: 'POST' }),
  approveQuotation: (id: string, comments?: string) =>
    apiRequest(`/quotations/${id}/approve`, {
      method: 'POST',
      body: JSON.stringify({ comments }),
    }),
  rejectQuotation: (id: string, reason: string) =>
    apiRequest(`/quotations/${id}/reject`, {
      method: 'POST',
      body: JSON.stringify({ reason }),
    }),
  generateQuotationPdf: (id: string) =>
    apiRequest(`/quotations/${id}/generate-pdf`, { method: 'POST' }),
  sendQuotationEmail: (id: string) =>
    apiRequest(`/quotations/${id}/send-email`, { method: 'POST' }),

  // Products
  getProducts: (params?: any) => {
    return apiRequest(`/products${toQueryString(params)}`);
  },
  getProduct: (id: string) => apiRequest(`/products/${id}`),
  createProduct: (data: any) =>
    apiRequest('/products', { method: 'POST', body: JSON.stringify(data) }),
  updateProduct: (id: string, data: any) =>
    apiRequest(`/products/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  archiveProduct: (id: string) =>
    apiRequest(`/products/${id}`, { method: 'DELETE' }),
  importProductsCsv: (formData: FormData) =>
    apiRequest('/products/import-csv', { method: 'POST', body: formData }),

  // Customers
  getCustomers: (search?: string) =>
    apiRequest(`/customers${search ? `?search=${encodeURIComponent(search)}` : ''}`),
  getCustomer: (id: string) => apiRequest(`/customers/${id}`),
  createCustomer: (data: any) =>
    apiRequest('/customers', { method: 'POST', body: JSON.stringify(data) }),
  updateCustomer: (id: string, data: any) =>
    apiRequest(`/customers/${id}`, { method: 'PUT', body: JSON.stringify(data) }),

  // Follow-ups
  getFollowUps: (params?: any) => {
    const q = new URLSearchParams(params as any).toString();
    return apiRequest(`/follow-ups${q ? `?${q}` : ''}`);
  },
  createFollowUp: (data: any) =>
    apiRequest('/follow-ups', { method: 'POST', body: JSON.stringify(data) }),
  updateFollowUp: (id: string, data: any) =>
    apiRequest(`/follow-ups/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  completeFollowUp: (id: string, outcome?: string, quotationStatus?: string) => {
    const q = new URLSearchParams({
      ...(outcome ? { outcome } : {}),
      ...(quotationStatus ? { quotation_status: quotationStatus } : {}),
    }).toString();
    return apiRequest(`/follow-ups/${id}/complete${q ? `?${q}` : ''}`, { method: 'POST' });
  },

  // AI Assistant
  askRfqChat: (rfqId: string, message: string) =>
    apiRequest('/ai/chat', {
      method: 'POST',
      body: JSON.stringify({ rfq_id: rfqId, message }),
    }),
  draftEmail: (quotationId: string, intent = 'quotation_delivery') =>
    apiRequest('/ai/draft-email', {
      method: 'POST',
      body: JSON.stringify({ quotation_id: quotationId, intent }),
    }),

  // Settings
  getOrganization: () => apiRequest('/settings/organization'),
  updateOrganization: (data: any) =>
    apiRequest('/settings/organization', { method: 'PUT', body: JSON.stringify(data) }),
};
