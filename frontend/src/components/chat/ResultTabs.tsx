import { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line } from 'recharts';
import { FileText, BarChart2, Code, ShieldCheck, CheckCircle2 } from 'lucide-react';
import { clsx } from 'clsx';
import { ChatResponse } from '@/api/chat';

interface ResultTabsProps {
  response: ChatResponse;
}

type TabId = 'summary' | 'chart' | 'sql' | 'evidence';

export default function ResultTabs({ response }: ResultTabsProps) {
  const [activeTab, setActiveTab] = useState<TabId>('summary');

  const tabs = [
    { id: 'summary', icon: FileText, label: 'Summary' },
    { id: 'chart', icon: BarChart2, label: 'Charts', disabled: !response.chart_data },
    { id: 'sql', icon: Code, label: 'Generated SQL', disabled: !response.sql },
    { id: 'evidence', icon: ShieldCheck, label: 'Evidence', disabled: !response.evidence?.length },
  ] as const;

  return (
    <div className="flex flex-col h-full max-h-[600px]">
      {/* Tab Header */}
      <div className="flex items-center gap-1 border-b bg-gray-50/80 px-2 py-2 overflow-x-auto">
        {tabs.map((t) => (
          <button
            key={t.id}
            onClick={() => setActiveTab(t.id)}
            disabled={t.disabled}
            className={clsx(
              'flex items-center gap-2 rounded-md px-3 py-1.5 text-xs font-medium transition-colors whitespace-nowrap',
              t.disabled && 'opacity-50 cursor-not-allowed',
              activeTab === t.id && !t.disabled
                ? 'bg-white text-primary shadow-sm ring-1 ring-gray-200'
                : 'text-gray-600 hover:bg-gray-100'
            )}
          >
            <t.icon size={14} />
            {t.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="flex-1 overflow-y-auto p-4 bg-white relative">
        {activeTab === 'summary' && (
          <div className="space-y-4">
            <h4 className="font-semibold text-gray-900">Analysis Summary</h4>
            <div className="rounded-lg bg-gray-50 p-4 border border-gray-100">
              <p className="text-gray-800 leading-relaxed whitespace-pre-wrap">{response.summary}</p>
            </div>
            {response.clarification_needed && (
              <div className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-amber-800">
                <p className="font-semibold mb-1">Clarification Needed</p>
                <p>{response.clarification_question}</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'chart' && response.chart_data && (
          <div className="h-[300px] w-full min-w-[500px]">
            <h4 className="font-semibold text-gray-900 mb-4">{response.chart_data.title || 'Chart'}</h4>
            <ResponsiveContainer width="100%" height="100%">
              {response.chart_data.type === 'line' ? (
                <LineChart data={response.chart_data.labels.map((l, i) => ({
                  name: l,
                  value: response.chart_data?.datasets[0].data[i] || 0
                }))}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
                  <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{fill: '#6B7280', fontSize: 12}} dy={10} />
                  <YAxis axisLine={false} tickLine={false} tick={{fill: '#6B7280', fontSize: 12}} dx={-10} />
                  <Tooltip contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                  <Line type="monotone" dataKey="value" stroke="hsl(var(--primary))" strokeWidth={3} dot={{r:4, fill: 'hsl(var(--primary))'}} />
                </LineChart>
              ) : (
                <BarChart data={response.chart_data.labels.map((l, i) => ({
                  name: l,
                  value: response.chart_data?.datasets[0].data[i] || 0
                }))}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
                  <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{fill: '#6B7280', fontSize: 12}} dy={10} />
                  <YAxis axisLine={false} tickLine={false} tick={{fill: '#6B7280', fontSize: 12}} dx={-10} />
                  <Tooltip cursor={{fill: '#F3F4F6'}} contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                  <Bar dataKey="value" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} maxBarSize={60} />
                </BarChart>
              )}
            </ResponsiveContainer>
          </div>
        )}

        {activeTab === 'sql' && response.sql && (
          <div className="space-y-3">
             <div className="flex items-center justify-between">
                <h4 className="font-semibold text-gray-900">Executed Query</h4>
                <div className="flex items-center gap-1.5 text-xs font-medium text-emerald-600 bg-emerald-50 px-2 py-1 rounded border border-emerald-100">
                  <CheckCircle2 size={14} /> Validated
                </div>
             </div>
             <pre className="overflow-x-auto rounded-lg bg-gray-900 p-4 font-mono text-sm text-gray-50 shadow-inner">
               <code>{response.sql}</code>
             </pre>
          </div>
        )}

        {activeTab === 'evidence' && response.evidence && (
          <div className="space-y-6">
             <h4 className="font-semibold text-gray-900">Supporting Evidence</h4>
             {response.evidence.map((ev, i) => (
                <div key={i} className="rounded-xl border border-gray-200 bg-white overflow-hidden shadow-sm">
                   <div className="bg-gray-50 px-4 py-3 border-b border-gray-200 flex items-center justify-between">
                     <span className="font-medium text-gray-800 text-sm">{ev.label}</span>
                   </div>
                   <div className="p-4 bg-white">
                      {ev.sql && (
                        <div className="mb-4">
                          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">Evidence Query</p>
                          <pre className="overflow-x-auto rounded bg-gray-50 border p-3 font-mono text-xs text-gray-800">{ev.sql}</pre>
                        </div>
                      )}
                      
                      {ev.rows && ev.rows.length > 0 ? (
                        <div className="overflow-x-auto rounded-lg border border-gray-200">
                           <table className="min-w-full divide-y divide-gray-200">
                             <thead className="bg-gray-50">
                               <tr>
                                 {Object.keys(ev.rows[0]).map(key => (
                                   <th key={key} className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">{key}</th>
                                 ))}
                               </tr>
                             </thead>
                             <tbody className="divide-y divide-gray-200 bg-white">
                               {ev.rows.slice(0,5).map((row, rowIdx) => (
                                 <tr key={rowIdx} className="hover:bg-gray-50 transition-colors">
                                   {Object.values(row).map((val: any, colIdx) => (
                                     <td key={colIdx} className="whitespace-nowrap px-4 py-2 text-sm text-gray-900">{String(val)}</td>
                                   ))}
                                 </tr>
                               ))}
                             </tbody>
                           </table>
                           {ev.rows.length > 5 && (
                              <div className="bg-gray-50 px-4 py-2 text-xs text-gray-500 border-t text-center">
                                Showing 5 of {ev.rows.length} rows...
                              </div>
                           )}
                        </div>
                      ) : (
                        <p className="text-sm text-gray-500 italic">No data returned</p>
                      )}
                   </div>
                </div>
             ))}
          </div>
        )}

      </div>
    </div>
  );
}
