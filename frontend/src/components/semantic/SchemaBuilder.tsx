import { useState, useEffect } from 'react';
import { Database, Plus, Table as TableIcon } from 'lucide-react';
import { useSemanticStore } from '@/store/semanticStore';
import { apiClient } from '@/api/client';

export default function SchemaBuilder() {
  const { tables, fetchConfig } = useSemanticStore();
  const [loading, setLoading] = useState(false);
  const [newTable, setNewTable] = useState('');

  const handleAddTable = async () => {
    if (!newTable.trim()) return;
    setLoading(true);
    try {
      await apiClient.post('/tables/', {
        name: newTable.trim(),
        description: 'Auto-added table'
      });
      setNewTable('');
      await fetchConfig();
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-lg font-medium leading-6 text-gray-900">Schema Builder</h3>
          <p className="mt-1 text-sm text-gray-500">
            Define allowlisted tables, columns, and relationships.
          </p>
        </div>
      </div>

      <div className="flex gap-2 mb-4 max-w-sm">
        <input 
          type="text" 
          placeholder="Table name (e.g. orders)" 
          className="flex-1 rounded-md border border-gray-300 px-3 py-1.5 text-sm ring-1 ring-transparent focus:border-primary focus:outline-none focus:ring-primary shadow-sm"
          value={newTable}
          onChange={(e) => setNewTable(e.target.value)}
        />
        <button 
          onClick={handleAddTable}
          disabled={loading || !newTable.trim()}
          className="flex items-center justify-center gap-1 rounded-md bg-primary px-3 py-1.5 text-sm font-medium text-white shadow-sm hover:bg-primary/90 disabled:opacity-50 transition-colors"
        >
          <Plus size={16} /> Add
        </button>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
        {tables.map(table => (
          <div key={table.id} className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm">
            <div className="flex items-center gap-2 border-b border-gray-100 pb-3">
              <TableIcon className="text-gray-400" size={18} />
              <h4 className="font-semibold text-gray-900">{table.name}</h4>
            </div>
            <div className="mt-3 space-y-2">
              <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">Columns</p>
              {table.columns?.length === 0 ? (
                <p className="text-sm text-gray-400 italic">No columns defined</p>
              ) : (
                table.columns?.map((col: any) => (
                  <div key={col.id} className="flex items-center justify-between text-sm py-1">
                    <span className="font-mono text-gray-700">{col.name}</span>
                    <div className="flex gap-1">
                      <span className="text-xs text-gray-400 bg-gray-50 px-1.5 py-0.5 rounded border">{col.data_type}</span>
                      {col.is_pii && <span className="text-xs text-red-600 bg-red-50 px-1.5 py-0.5 rounded border border-red-100">PII</span>}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
