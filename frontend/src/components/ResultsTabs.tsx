import { useState } from 'react';
import { FileText, BarChart2, Code, ShieldCheck, FileOutput } from 'lucide-react';

interface ResultsTabsProps {
    response: string;
    sql?: string;
    data?: any[];
    evidence?: any[];
}

export default function ResultsTabs({ response, sql, data, evidence }: ResultsTabsProps) {
    const [activeTab, setActiveTab] = useState('summary');

    const tabs = [
        { id: 'summary', icon: FileText, label: 'Summary' },
        { id: 'charts', icon: BarChart2, label: 'Charts' },
        { id: 'sql', icon: Code, label: 'SQL' },
        { id: 'evidence', icon: ShieldCheck, label: 'Evidence' },
        { id: 'report', icon: FileOutput, label: 'Report' },
    ];

    return (
        <div className="flex flex-col h-full bg-black/20 rounded-lg p-4 space-y-4">
            <div className="flex space-x-2 border-b border-white/10 pb-2">
                {tabs.map((tab) => (
                    <button
                        key={tab.id}
                        onClick={() => setActiveTab(tab.id)}
                        className={`flex items-center space-x-2 px-3 py-1.5 rounded-md text-sm transition-all ${activeTab === tab.id
                                ? 'bg-white/10 text-white shadow-sm'
                                : 'text-muted-foreground hover:bg-white/5 hover:text-white'
                            }`}
                    >
                        <tab.icon size={16} />
                        <span>{tab.label}</span>
                    </button>
                ))}
            </div>

            <div className="flex-1 overflow-auto min-h-[300px]">
                {activeTab === 'summary' && (
                    <div className="prose prose-invert max-w-none">
                        <p className="whitespace-pre-wrap leading-relaxed">{response}</p>
                    </div>
                )}

                {activeTab === 'charts' && (
                    <div className="h-full flex items-center justify-center text-muted-foreground">
                        {data && data.length > 0 ? (
                            <div className="w-full h-full flex flex-col items-center">
                                <p className="mb-4">Basic Chart Visualization Placeholder</p>
                                <pre className="bg-black/40 p-4 rounded text-xs w-full overflow-auto">
                                    {JSON.stringify(data.slice(0, 3), null, 2)}
                                    {data.length > 3 && `\n... ${data.length - 3} more rows`}
                                </pre>
                            </div>
                        ) : (
                            <p>No data to visualize</p>
                        )}
                    </div>
                )}

                {activeTab === 'sql' && (
                    <div className="relative">
                        <pre className="p-4 rounded-lg bg-black/50 text-green-400 font-mono text-sm overflow-x-auto border border-white/5">
                            {sql || "-- No SQL Generated"}
                        </pre>
                    </div>
                )}

                {activeTab === 'evidence' && (
                    <div className="space-y-2">
                        {evidence && evidence.length > 0 ? (
                            evidence.map((ev, i) => (
                                <div key={i} className="glass-card p-3">
                                    <h4 className="font-semibold text-sm mb-1">{ev.query_type || "Evidence Query"}</h4>
                                    <pre className="text-xs text-muted-foreground">{ev.sql}</pre>
                                </div>
                            ))
                        ) : (
                            <div className="text-muted-foreground text-sm italic">No automated evidence collected.</div>
                        )}
                    </div>
                )}

                {activeTab === 'report' && (
                    <div className="flex items-center justify-center h-full">
                        <button className="px-4 py-2 bg-primary text-primary-foreground rounded-lg hover:bg-white/90 transition-colors">
                            Download Report (PDF)
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
}
