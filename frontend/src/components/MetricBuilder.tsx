import { useState } from 'react';
import { LayoutDashboard, Save, Play } from 'lucide-react';

export default function MetricBuilder() {
    const [formData, setFormData] = useState({
        name: '',
        description: '',
        numerator: 'SUM(amount)',
        denominator: '',
        grain: 'month'
    });

    return (
        <div className="p-6 h-full flex flex-col max-w-4xl mx-auto w-full">
            <div className="mb-6">
                <h2 className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-400">
                    Metric Builder
                </h2>
                <p className="text-muted-foreground">Define and test new business metrics.</p>
            </div>

            <div className="glass-panel p-6 space-y-6">
                <div className="grid grid-cols-2 gap-6">
                    <div className="space-y-2">
                        <label className="text-sm font-medium">Metric Name</label>
                        <input
                            type="text"
                            className="w-full bg-black/20 border border-white/10 rounded-lg px-4 py-2 focus:ring-1 focus:ring-blue-500 outline-none"
                            placeholder="e.g. Monthly Recurring Revenue"
                            value={formData.name}
                            onChange={e => setFormData({ ...formData, name: e.target.value })}
                        />
                    </div>
                    <div className="space-y-2">
                        <label className="text-sm font-medium">Default Grain</label>
                        <select
                            className="w-full bg-black/20 border border-white/10 rounded-lg px-4 py-2 focus:ring-1 focus:ring-blue-500 outline-none"
                            value={formData.grain}
                            onChange={e => setFormData({ ...formData, grain: e.target.value })}
                        >
                            <option value="day">Day</option>
                            <option value="week">Week</option>
                            <option value="month">Month</option>
                            <option value="year">Year</option>
                        </select>
                    </div>
                </div>

                <div className="space-y-2">
                    <label className="text-sm font-medium">Description</label>
                    <textarea
                        className="w-full bg-black/20 border border-white/10 rounded-lg px-4 py-2 focus:ring-1 focus:ring-blue-500 outline-none h-20 resize-none"
                        placeholder="What does this metric measure?"
                        value={formData.description}
                        onChange={e => setFormData({ ...formData, description: e.target.value })}
                    />
                </div>

                <div className="grid grid-cols-2 gap-6">
                    <div className="space-y-2">
                        <label className="text-sm font-medium text-green-400">Numerator SQL</label>
                        <div className="relative">
                            <textarea
                                className="w-full bg-black/20 border border-green-500/20 rounded-lg px-4 py-2 focus:ring-1 focus:ring-green-500 outline-none font-mono text-sm h-32"
                                value={formData.numerator}
                                onChange={e => setFormData({ ...formData, numerator: e.target.value })}
                            />
                        </div>
                    </div>
                    <div className="space-y-2">
                        <label className="text-sm font-medium text-orange-400">Denominator SQL (Optional)</label>
                        <div className="relative">
                            <textarea
                                className="w-full bg-black/20 border border-orange-500/20 rounded-lg px-4 py-2 focus:ring-1 focus:ring-orange-500 outline-none font-mono text-sm h-32"
                                placeholder="NULL"
                                value={formData.denominator}
                                onChange={e => setFormData({ ...formData, denominator: e.target.value })}
                            />
                        </div>
                    </div>
                </div>

                <div className="pt-4 flex justify-end space-x-4 border-t border-white/10">
                    <button className="flex items-center space-x-2 px-4 py-2 rounded-lg hover:bg-white/5 transition-colors">
                        <Play size={18} />
                        <span>Test SQL</span>
                    </button>
                    <button className="flex items-center space-x-2 bg-primary text-primary-foreground px-6 py-2 rounded-lg hover:opacity-90 shadow-lg shadow-blue-500/20">
                        <Save size={18} />
                        <span>Save Metric</span>
                    </button>
                </div>
            </div>
        </div>
    );
}
