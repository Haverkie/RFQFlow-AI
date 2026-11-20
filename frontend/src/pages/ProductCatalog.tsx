import React, { useState, useEffect } from 'react';
import {
  Boxes,
  Search,
  Filter,
  Download,
  Upload,
  Plus,
  CheckCircle2,
  AlertCircle,
  Archive,
  Edit,
  Tag
} from 'lucide-react';
import { api } from '../api/client';
import { Product } from '../types';

export const ProductCatalog: React.FC = () => {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [stockFilter, setStockFilter] = useState('');

  // CSV Import Modal
  const [showImportModal, setShowImportModal] = useState(false);
  const [csvFile, setCsvFile] = useState<File | null>(null);
  const [importStatus, setImportStatus] = useState<string | null>(null);

  // New Product Modal
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newProduct, setNewProduct] = useState<Partial<Product>>({
    sku: '',
    name: '',
    category: 'Industrial Valves',
    description: '',
    unit_of_measurement: 'PCS',
    base_selling_price: '5000.00',
    currency: 'INR',
    hsn_code: '8481',
    tax_rate_percent: 18,
    stock_status: 'in_stock',
    stock_quantity: 50,
    lead_time_days: 7,
  });

  useEffect(() => {
    fetchProducts();
  }, [categoryFilter, stockFilter]);

  const fetchProducts = async () => {
    setLoading(true);
    try {
      const data = await api.getProducts({
        category: categoryFilter || undefined,
        stock_status: stockFilter || undefined,
        search: search || undefined,
      });
      setProducts(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    fetchProducts();
  };

  const handleArchive = async (id: string, sku: string) => {
    if (!confirm(`Are you sure you want to archive product ${sku}?`)) return;
    try {
      await api.archiveProduct(id);
      await fetchProducts();
    } catch (err: any) {
      alert(`Error archiving product: ${err.message}`);
    }
  };

  const handleImportCsv = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!csvFile) return;
    const formData = new FormData();
    formData.append('file', csvFile);

    try {
      const res = await api.importProductsCsv(formData);
      setImportStatus(`Imported ${res.imported} new items, updated ${res.updated} items.`);
      await fetchProducts();
    } catch (err: any) {
      setImportStatus(`Import failed: ${err.message}`);
    }
  };

  const handleCreateProduct = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.createProduct({
        ...newProduct,
        technical_specifications: {},
      });
      setShowCreateModal(false);
      await fetchProducts();
    } catch (err: any) {
      alert(`Error creating product: ${err.message}`);
    }
  };

  const categories = [
    'Industrial Valves',
    'Pneumatic Cylinders',
    'Electric Motors',
    'Hydraulic Components',
    'Industrial Sensors',
    'Industrial Pumps',
  ];

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-16">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-[#171717]">
            Verified Product Catalogue
          </h1>
          <p className="text-xs text-[#171717]/60 mt-0.5">
            Pre-approved industrial specifications, technical parameters, and verified base pricing.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <a
            href="/api/v1/products/export-csv"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded border border-[#171717]/20 bg-white text-xs font-medium text-[#171717] hover:border-[#171717]"
          >
            <Download size={13} />
            Export CSV
          </a>
          <button
            onClick={() => setShowImportModal(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded border border-[#171717]/20 bg-white text-xs font-medium text-[#171717] hover:border-[#171717]"
          >
            <Upload size={13} />
            Import CSV
          </button>
          <button
            onClick={() => setShowCreateModal(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold hover:bg-[#171717]/90"
          >
            <Plus size={14} className="text-[#D6FF64]" />
            New Product
          </button>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="flex flex-col sm:flex-row items-center gap-3 bg-white p-3 rounded-lg border border-[#171717]/15">
        <form onSubmit={handleSearchSubmit} className="relative flex-1 w-full">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-[#171717]/40" />
          <input
            type="text"
            placeholder="Search catalogue by SKU, technical name, or specs..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/15 rounded focus:border-[#171717] outline-none"
          />
        </form>

        <div className="flex items-center gap-2 w-full sm:w-auto">
          <Filter size={14} className="text-[#171717]/50" />
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="px-2.5 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/15 rounded text-[#171717] outline-none"
          >
            <option value="">All Categories</option>
            {categories.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
          <select
            value={stockFilter}
            onChange={(e) => setStockFilter(e.target.value)}
            className="px-2.5 py-1.5 text-xs bg-[#F7F7F4] border border-[#171717]/15 rounded text-[#171717] outline-none"
          >
            <option value="">All Stock</option>
            <option value="in_stock">In Stock</option>
            <option value="low_stock">Low Stock</option>
            <option value="out_of_stock">Out of Stock</option>
          </select>
        </div>
      </div>

      {/* Products Table */}
      <div className="bg-white rounded-lg border border-[#171717]/15 overflow-hidden shadow-sm">
        {loading ? (
          <div className="p-12 text-center text-xs text-[#171717]/60">Loading catalogue...</div>
        ) : products.length === 0 ? (
          <div className="p-12 text-center">
            <Boxes size={32} className="mx-auto text-[#171717]/30 mb-3" />
            <p className="text-xs font-semibold text-[#171717]">No Products Found</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#171717] text-[#F7F7F4] uppercase font-semibold text-[10px] tracking-wider">
                <tr>
                  <th className="py-3 px-4">SKU</th>
                  <th className="py-3 px-4">Product Name & Category</th>
                  <th className="py-3 px-4">HSN Code</th>
                  <th className="py-3 px-4 text-center">Stock</th>
                  <th className="py-3 px-4 text-center">Lead Time</th>
                  <th className="py-3 px-4 text-right">Base Price (INR)</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#171717]/10">
                {products.map((p) => (
                  <tr key={p.id} className="hover:bg-[#F7F7F4]/60 transition-colors">
                    <td className="py-3 px-4 font-mono font-bold text-[#171717]">
                      {p.sku}
                      {p.is_demo_data && (
                        <span className="block text-[9px] font-normal text-[#171717]/40 uppercase tracking-tighter">
                          Demo Data
                        </span>
                      )}
                    </td>
                    <td className="py-3 px-4">
                      <div className="font-semibold text-[#171717]">{p.name}</div>
                      <div className="text-[11px] text-[#171717]/50">{p.category}</div>
                      {p.description && (
                        <div className="text-[10px] text-[#171717]/60 mt-0.5 line-clamp-1 max-w-md">
                          {p.description}
                        </div>
                      )}
                    </td>
                    <td className="py-3 px-4 font-mono text-[11px] text-[#171717]/70">
                      {p.hsn_code || '8481'}
                    </td>
                    <td className="py-3 px-4 text-center">
                      <span
                        className={`inline-block px-2 py-0.5 rounded text-[10px] font-medium ${
                          p.stock_status === 'in_stock'
                            ? 'bg-green-100 text-green-800'
                            : p.stock_status === 'low_stock'
                            ? 'bg-amber-100 text-amber-800'
                            : 'bg-red-100 text-red-800'
                        }`}
                      >
                        {p.stock_status.replace('_', ' ').toUpperCase()} ({p.stock_quantity})
                      </span>
                    </td>
                    <td className="py-3 px-4 text-center text-[11px] text-[#171717]/70">
                      {p.lead_time_days} days
                    </td>
                    <td className="py-3 px-4 text-right font-mono font-bold text-[#171717]">
                      ₹{Number(p.base_selling_price).toLocaleString('en-IN', { minimumFractionDigits: 2 })}
                    </td>
                    <td className="py-3 px-4 text-right">
                      <button
                        onClick={() => handleArchive(p.id, p.sku)}
                        className="p-1 rounded text-[#171717]/50 hover:text-red-600 transition-colors"
                        title="Archive product"
                      >
                        <Archive size={14} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* CSV Import Modal */}
      {showImportModal && (
        <div className="fixed inset-0 bg-[#171717]/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-lg border border-[#171717]/20 p-6 max-w-md w-full space-y-4">
            <h2 className="text-sm font-bold text-[#171717]">Import Product Catalogue CSV</h2>
            <form onSubmit={handleImportCsv} className="space-y-3">
              <input
                type="file"
                accept=".csv"
                onChange={(e) => setCsvFile(e.target.files ? e.target.files[0] : null)}
                className="w-full text-xs"
              />
              {importStatus && (
                <div className="p-2 rounded bg-[#D6FF64]/40 text-xs font-medium">
                  {importStatus}
                </div>
              )}
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowImportModal(false)}
                  className="px-3 py-1.5 rounded border border-[#171717]/20 text-xs"
                >
                  Close
                </button>
                <button
                  type="submit"
                  disabled={!csvFile}
                  className="px-4 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold disabled:opacity-50"
                >
                  Start CSV Import
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Create Product Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-[#171717]/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-lg border border-[#171717]/20 p-6 max-w-lg w-full space-y-4">
            <h2 className="text-sm font-bold text-[#171717]">Add New Catalogue Product</h2>
            <form onSubmit={handleCreateProduct} className="space-y-3 text-xs">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-[11px] block font-medium">SKU *</label>
                  <input
                    type="text"
                    required
                    value={newProduct.sku}
                    onChange={(e) => setNewProduct({ ...newProduct, sku: e.target.value })}
                    placeholder="VLV-NEW-01"
                    className="w-full px-2 py-1 bg-[#F7F7F4] border rounded"
                  />
                </div>
                <div>
                  <label className="text-[11px] block font-medium">Category</label>
                  <select
                    value={newProduct.category}
                    onChange={(e) => setNewProduct({ ...newProduct, category: e.target.value })}
                    className="w-full px-2 py-1 bg-[#F7F7F4] border rounded"
                  >
                    {categories.map((c) => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </select>
                </div>
                <div className="col-span-2">
                  <label className="text-[11px] block font-medium">Product Name *</label>
                  <input
                    type="text"
                    required
                    value={newProduct.name}
                    onChange={(e) => setNewProduct({ ...newProduct, name: e.target.value })}
                    className="w-full px-2 py-1 bg-[#F7F7F4] border rounded"
                  />
                </div>
                <div>
                  <label className="text-[11px] block font-medium">Base Selling Price (INR) *</label>
                  <input
                    type="number"
                    required
                    value={newProduct.base_selling_price as string}
                    onChange={(e) => setNewProduct({ ...newProduct, base_selling_price: e.target.value })}
                    className="w-full px-2 py-1 bg-[#F7F7F4] border rounded"
                  />
                </div>
                <div>
                  <label className="text-[11px] block font-medium">HSN Code</label>
                  <input
                    type="text"
                    value={newProduct.hsn_code}
                    onChange={(e) => setNewProduct({ ...newProduct, hsn_code: e.target.value })}
                    className="w-full px-2 py-1 bg-[#F7F7F4] border rounded"
                  />
                </div>
              </div>
              <div className="flex justify-end gap-2 pt-2 border-t">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-3 py-1.5 rounded border text-xs"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded bg-[#171717] text-[#F7F7F4] text-xs font-semibold"
                >
                  Save Product
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
