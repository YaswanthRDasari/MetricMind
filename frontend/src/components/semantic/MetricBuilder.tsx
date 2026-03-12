import { useState, useEffect } from 'react';
import { Calculator, Plus, Play, Trash2 } from 'lucide-react';
import { useSemanticStore } from '@/store/semanticStore';
import { semanticApi } from '@/api/semantic';
import { clsx } from 'clsx';

export default function MetricBuilder() {
  const { metrics, fetchMetrics, connections } = useSemanticStore();
  const [loading, setLoading] = useState(false);
  const [testResult, setTestResult] = useState<any>(null);
  const [testingId, setTestingId] = useState<number | null>(null);

  useEffect(() => {
    fetchMetrics();
  }, [fetchMetrics]);

  const handleTestSql = async (metricId: number) => {
    if (connections.length === 0) {
      alert("No database connections available to test SQL.");
      return;
    }
    setTestingId(metricId);
    setTestResult(null);
    try {
      const dbId = connections[0].id;
      const result = await semanticApi.testMetricSql(metricId, dbId);
      setTestResult({ metricId, sql: result.sql, rows: result.rows, error: result.error });
    } catch (e: any) {
      setTestResult({ metricId, error: e.response?.data?.detail || e.message });
    } finally {
      setTestingId(null);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this metric?')) return;
    setLoading(true);
    try {
      await semanticApi.deleteMetric(id);
      await fetchMetrics();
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
          <h3 className="text-lg font-medium leading-6 text-gray-900">Metrics</h3>
          <p className="mt-1 text-sm text-gray-500">
            Define reusable business metrics and their SQL formulas.
          </p>
        </div>
        <button 
          className="flex items-center justify-center gap-2 rounded-md bg-primary px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-primary/90 transition-colors"
        >
          <Plus size={16} /> New Metric
        </button>
      </div>

      <div className="grid grid-cols-1 gap-6">
        {metrics.map(metric => (
          <div key={metric.id} className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm overflow-hidden">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-100 text-emerald-700">
                  <Calculator size={20} />
                </div>
                <div>
                  <h4 className="text-lg font-semibold text-gray-900">{metric.name}</h4>
                  <p className="text-sm text-gray-500 mt-0.5">{metric.description}</p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => handleTestSql(metric.id)}
                  disabled={testingId === metric.id}
                  className="flex items-center gap-1.5 rounded-md border border-gray-200 bg-white px-3 py-1.5 text-sm font-medium text-gray-700 shadow-sm hover:bg-gray-50 transition-colors disabled:opacity-50"
                  title="Test generated SQL against DB"
                >
                  <Play size={14} className={testingId === metric.id ? "animate-pulse text-amber-500" : "text-emerald-600"} />
                  {testingId === metric.id ? 'Testing...' : 'Test SQL'}
                </button>
                <button
                  onClick={() => handleDelete(metric.id)}
                  disabled={loading}
                  className="p-1.5 text-gray-400 hover:text-red-600 transition-colors"
                  title="Delete Metric"
                >
                  <Trash2 size={16} />
                </button>
              </div>
            </div>

            <div className="mt-5 grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-3">
                 <div>
                    <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider block mb-1">Formula</span>
                    <code className="text-sm bg-gray-50 px-2 py-1 rounded border font-mono text-gray-800">
                      {metric.formula_sql || `${metric.numerator_sql} / ${metric.denominator_sql}`}
                    </code>
                 </div>
                 {metric.filters?.length > 0 && (
                   <div>
                      <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider block mb-1">Filters</span>
                      <div className="flex flex-wrap gap-1.5">
                        {metric.filters.map((f: any, i: number) => (
                           <span key={i} className="text-xs bg-blue-50 text-blue-700 border border-blue-100 px-2 py-0.5 rounded">
                             {f.column} {f.operator} {f.value}
                           </span>
                        ))}
                      </div>
                   </div>
                 )}
                 <div>
                    <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider block mb-1">Synonyms</span>
                    <div className="flex flex-wrap gap-1.5">
                      {metric.synonyms?.map((s: string, i: number) => (
                         <span key={i} className="text-xs bg-gray-100 text-gray-600 border border-gray-200 px-2 py-0.5 rounded">
                           {s}
                         </span>
                      )) || <span className="text-xs text-gray-400 italic">None</span>}
                    </div>
                 </div>
              </div>

              {testResult?.metricId === metric.id && (
                <div className="rounded-lg border border-gray-200 bg-gray-50 p-4 h-full flex flex-col">
                  <h5 className="text-sm font-semibold text-gray-900 mb-2 flex justify-between items-center">
                    Test Results
                    <button onClick={() => setTestResult(null)} className="text-xs text-gray-400 hover:text-gray-600">Close</button>
                  </h5>
                  {testResult.error ? (
                    <div className="rounded bg-red-50 p-3 text-sm text-red-700 border border-red-100 flex-1">
                      {testResult.error}
                    </div>
                  ) : (
                    <div className="flex-1 flex flex-col min-h-0">
                      <p className="text-xs font-medium text-gray-500 mb-1">Compiled SQL:</p>
                      <pre className="text-xs bg-gray-900 text-gray-50 p-2 rounded overflow-x-auto mb-3 max-h-24">
                        <code>{testResult.sql}</code>
                      </pre>
                      <p className="text-xs font-medium text-gray-500 mb-1">Result ({testResult.rows?.length || 0} rows):</p>
                      <div className="overflow-x-auto bg-white border rounded">
                        <table className="min-w-full divide-y divide-gray-200 text-xs">
                           <thead className="bg-gray-50 text-gray-500 sticky top-0">
                             <tr>
                               {testResult.rows && testResult.rows[0] && Object.keys(testResult.rows[0]).map(k => <th key={k} className="px-2 py-1 text-left font-medium">{k}</th>)}
                             </tr>
                           </thead>
                           <tbody className="divide-y divide-gray-200">
                             {testResult.rows?.slice(0, 3).map((r: any, i: number) => (
                                <tr key={i}>
                                  {Object.values(r).map((v: any, j: number) => <td key={j} className="px-2 py-1 text-gray-900">{String(v)}</td>)}
                                </tr>
                             ))}
                           </tbody>
                        </table>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
