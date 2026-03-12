import { useState } from 'react';
import { useSemanticStore } from '@/store/semanticStore';
import { clsx } from 'clsx';
import SchemaBuilder from '@/components/semantic/SchemaBuilder';
import MetricBuilder from '@/components/semantic/MetricBuilder';

type TabId = 'metrics' | 'schema' | 'terms' | 'policies' | 'connections';

export default function SemanticLayerPage() {
  const [activeTab, setActiveTab] = useState<TabId>('metrics');
  const { policy } = useSemanticStore();

  const tabs = [
    { id: 'metrics', label: 'Metrics' },
    { id: 'schema', label: 'Schema Builder' },
    { id: 'terms', label: 'Terms & Synonyms' },
    { id: 'policies', label: 'Policy Settings' },
    { id: 'connections', label: 'Connections' },
  ] as const;

  return (
    <div className="flex h-full flex-col overflow-hidden">
      <div className="mb-6 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-gray-900">Semantic Layer</h1>
          <p className="mt-1 text-sm text-gray-500">
            Configure the governed data model for your BI Agent.
          </p>
        </div>
        <div className="flex items-center gap-4">
          {policy && (
             <div className="flex items-center gap-2 px-3 py-1.5 bg-blue-50 text-blue-700 rounded-md border border-blue-100 text-sm">
               <span className="relative flex h-2 w-2">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-blue-500"></span>
                </span>
               Policy: Active
             </div>
          )}
        </div>
      </div>

      <div className="flex-1 flex flex-col bg-white rounded-2xl border shadow-sm overflow-hidden">
        {/* Tab Navigation */}
        <div className="border-b px-4">
          <nav className="-mb-px flex space-x-6 overflow-x-auto">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as TabId)}
                className={clsx(
                  'whitespace-nowrap border-b-2 py-4 px-1 text-sm font-medium transition-colors',
                  activeTab === tab.id
                    ? 'border-primary text-primary'
                    : 'border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700'
                )}
              >
                {tab.label}
              </button>
            ))}
          </nav>
        </div>

        {/* Tab Content Area */}
        <div className="flex-1 overflow-y-auto p-6 bg-gray-50/30">
          {activeTab === 'metrics' && <MetricBuilder />}
          {activeTab === 'schema' && <SchemaBuilder />}
          
          {/* Placeholders for secondary tabs to keep scope focused */}
          {['terms', 'policies', 'connections'].includes(activeTab) && (
            <div className="flex h-64 flex-col items-center justify-center text-center text-gray-500">
              <div className="rounded-full bg-gray-100 p-3 mb-3">
                <svg className="h-6 w-6 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
                </svg>
              </div>
              <h3 className="text-lg font-medium text-gray-900 mb-1">{tabs.find(t => t.id === activeTab)?.label}</h3>
              <p className="text-sm">This section is available via API and seeded data. UI implementation is planned for v1.1.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
