import { useState } from 'react';
import { LayoutDashboard, Database, Settings, MessageSquare, Shield } from 'lucide-react';
import ChatInterface from './components/ChatInterface';
import MetricBuilder from './components/MetricBuilder';
import SchemaBuilder from './components/SchemaBuilder';

function App() {
    const [activeTab, setActiveTab] = useState('chat');

    const tabs = [
        { id: 'chat', icon: MessageSquare, label: 'Analyst' },
        { id: 'schema', icon: Database, label: 'Schema' },
        { id: 'metrics', icon: LayoutDashboard, label: 'Metrics' },
        { id: 'policies', icon: Shield, label: 'Governance' },
        { id: 'settings', icon: Settings, label: 'Settings' },
    ];

    return (
        <div className="flex h-screen w-full bg-background overflow-hidden text-foreground">
            {/* Sidebar */}
            <aside className="w-16 md:w-64 glass-panel m-4 flex flex-col items-center md:items-stretch py-6 space-y-4">
                <div className="px-4 mb-4 flex items-center justify-center md:justify-start space-x-2">
                    <div className="w-8 h-8 bg-blue-500 rounded-lg flex items-center justify-center neon-glow">
                        <span className="font-bold text-white">M</span>
                    </div>
                    <span className="hidden md:block font-bold text-xl tracking-tight">MetricMind</span>
                </div>

                <nav className="flex-1 space-y-2 px-2">
                    {tabs.map((tab) => (
                        <button
                            key={tab.id}
                            onClick={() => setActiveTab(tab.id)}
                            className={`w-full flex items-center space-x-3 px-3 py-2 rounded-lg transition-all duration-200 ${activeTab === tab.id
                                    ? 'bg-primary text-primary-foreground shadow-lg'
                                    : 'hover:bg-white/10 text-muted-foreground hover:text-white'
                                }`}
                        >
                            <tab.icon size={20} />
                            <span className="hidden md:block font-medium">{tab.label}</span>
                        </button>
                    ))}
                </nav>

                <div className="px-4">
                    <div className="text-xs text-muted-foreground text-center md:text-left">
                        <p>v1.0.0</p>
                        <p className="hidden md:block">Connected to MySQL</p>
                    </div>
                </div>
            </aside>

            {/* Main Content */}
            <main className="flex-1 flex flex-col m-4 ml-0 glass-panel overflow-hidden relative">
                <div className="absolute inset-0 bg-gradient-to-br from-blue-500/5 to-purple-500/5 pointer-events-none" />

                {activeTab === 'chat' && <ChatInterface />}
                {activeTab === 'schema' && <SchemaBuilder />}
                {activeTab === 'metrics' && <MetricBuilder />}

                {(activeTab === 'policies' || activeTab === 'settings') && (
                    <div className="flex items-center justify-center h-full text-muted-foreground">
                        <p>This module is not implemented in the demo.</p>
                    </div>
                )}
            </main>
        </div>
    );
}

export default App;
