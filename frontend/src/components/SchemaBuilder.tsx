import { useState } from 'react';
import { Database, Lock, Search, Plus } from 'lucide-react';

export default function SchemaBuilder() {
    const [tables] = useState([
        { name: 'orders', columns: ['id', 'amount', 'customer_id', 'date'], pii: ['customer_id'] },
        { name: 'customers', columns: ['id', 'name', 'email', 'address'], pii: ['name', 'email', 'address'] },
        { name: 'products', columns: ['id', 'name', 'category', 'price'], pii: [] },
    ]);

    return (
        <div className="p-6 h-full flex flex-col max-w-6xl mx-auto w-full">
            <div className="flex justify-between items-center mb-6">
                <div>
                    <h2 className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-400">
                        Schema Builder
                    </h2>
                    <p className="text-muted-foreground">Manage tables, columns, and privacy policies.</p>
                </div>
                <button className="flex items-center space-x-2 bg-primary text-primary-foreground px-4 py-2 rounded-lg hover:opacity-90">
                    <Plus size={18} />
                    <span>Sync Schema</span>
                </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {tables.map((table) => (
                    <div key={table.name} className="glass-card p-4 space-y-4">
                        <div className="flex items-center justify-between border-b border-white/10 pb-2">
                            <div className="flex items-center space-x-2">
                                <Database size={18} className="text-blue-400" />
                                <h3 className="font-semibold">{table.name}</h3>
                            </div>
                            <span className="text-xs px-2 py-1 rounded bg-white/5 text-muted-foreground">{table.columns.length} cols</span>
                        </div>

                        <div className="space-y-2">
                            {table.columns.map((col) => (
                                <div key={col} className="flex items-center justify-between text-sm p-2 rounded hover:bg-white/5 group">
                                    <span className="text-muted-foreground group-hover:text-white transition-colors">{col}</span>
                                    {table.pii.includes(col) && (
                                        <div className="flex items-center space-x-1 text-red-400">
                                            <Lock size={12} />
                                            <span className="text-[10px]">PII</span>
                                        </div>
                                    )}
                                </div>
                            ))}
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
