import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { api } from '../api/client';
import type { StateSummary } from '../types';
import LoadingSkeleton from '../components/shared/LoadingSkeleton';
import { formatCurrency, formatNumber } from '../utils/formatters';
import { CHART_COLORS } from '../utils/colors';

const VALID_STATES = new Set([
    'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'DC', 'FL', 'GA', 'HI', 'ID',
    'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD', 'MA', 'MI', 'MN', 'MS', 'MO',
    'MT', 'NE', 'NV', 'NH', 'NJ', 'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA',
    'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY',
    'PR', 'VI', 'GU', 'MP', 'AS'
]);

export default function StateComparison() {
    const [states, setStates] = useState<StateSummary[]>([]);
    const [selected, setSelected] = useState<string[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        api.getStates().then(d => { setStates(d); setLoading(false); }).catch(() => setLoading(false));
    }, []);

    const toggle = (code: string) => {
        setSelected(p => p.includes(code) ? p.filter(s => s !== code) : p.length < 4 ? [...p, code] : p);
    };

    if (loading) return <div className="mx-auto max-w-7xl p-6"><LoadingSkeleton rows={8} /></div>;

    const compared = states.filter(s => selected.includes(s.state));
    const colors = [CHART_COLORS.primary, CHART_COLORS.secondary, CHART_COLORS.accent, '#F59E0B'];

    return (
        <div className="mx-auto max-w-7xl p-6 space-y-6">
            <h1 className="text-2xl font-bold text-white">State Comparison</h1>
            <p className="text-sm text-slate-400">Select 2–4 states to compare</p>

            <div className="glass-card p-4">
                <div className="flex flex-wrap gap-2">
                    {states.filter(s => VALID_STATES.has(s.state.toUpperCase())).sort((a, b) => a.state.localeCompare(b.state)).map(s => (
                        <button key={s.state} onClick={() => toggle(s.state)}
                            className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition-all ${selected.includes(s.state) ? 'bg-blue-600 text-white ring-2 ring-blue-400' : 'border border-slate-600 text-slate-400 hover:bg-slate-800'}`}>
                            {s.state}
                        </button>
                    ))}
                </div>
                <p className="mt-2 text-xs text-slate-500">{selected.length}/4: {selected.join(', ') || 'none'}</p>
            </div>

            {compared.length >= 2 ? (
                <>
                    <div className="glass-card overflow-x-auto">
                        <table className="data-table">
                            <thead><tr><th>Metric</th>{compared.map((s, i) => <th key={s.state} style={{ color: colors[i] }}>{s.state}</th>)}</tr></thead>
                            <tbody>
                                <tr><td className="text-slate-400">Providers</td>{compared.map(s => <td key={s.state} className="font-mono text-white">{formatNumber(s.total_providers)}</td>)}</tr>
                                <tr><td className="text-slate-400">Total Paid</td>{compared.map(s => <td key={s.state} className="font-mono text-white">{formatCurrency(s.total_paid)}</td>)}</tr>
                                <tr><td className="text-slate-400">Flagged</td>{compared.map(s => <td key={s.state} className="font-mono text-orange-400">{s.flagged_providers}</td>)}</tr>
                                <tr><td className="text-slate-400">Critical</td>{compared.map(s => <td key={s.state} className="font-mono text-red-400">{s.critical_count}</td>)}</tr>
                                <tr><td className="text-slate-400">Avg Risk</td>{compared.map(s => <td key={s.state} className="font-mono text-white">{s.avg_risk_score.toFixed(1)}</td>)}</tr>
                            </tbody>
                        </table>
                    </div>
                    <div className="grid gap-6 md:grid-cols-2">
                        <div className="glass-card p-6">
                            <h3 className="mb-3 text-sm font-semibold text-slate-400">Total Paid</h3>
                            <ResponsiveContainer width="100%" height={250}>
                                <BarChart data={compared.map((s, i) => ({ state: s.state, total_paid: s.total_paid, fill: colors[i] }))}>
                                    <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                                    <XAxis dataKey="state" stroke={CHART_COLORS.text} />
                                    <YAxis stroke={CHART_COLORS.text} fontSize={11} tickFormatter={formatCurrency} />
                                    <Tooltip contentStyle={{ background: '#1E293B', border: '1px solid #334155', borderRadius: 8 }} formatter={(v: any) => [formatCurrency(v), 'Paid']} />
                                    <Bar dataKey="total_paid" radius={[6, 6, 0, 0]} />
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                        <div className="glass-card p-6">
                            <h3 className="mb-3 text-sm font-semibold text-slate-400">Avg Risk Score</h3>
                            <ResponsiveContainer width="100%" height={250}>
                                <BarChart data={compared.map((s, i) => ({ state: s.state, risk: s.avg_risk_score, fill: colors[i] }))}>
                                    <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                                    <XAxis dataKey="state" stroke={CHART_COLORS.text} />
                                    <YAxis stroke={CHART_COLORS.text} domain={[0, 100]} />
                                    <Tooltip contentStyle={{ background: '#1E293B', border: '1px solid #334155', borderRadius: 8 }} />
                                    <Bar dataKey="risk" radius={[6, 6, 0, 0]} />
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </>
            ) : (
                <div className="glass-card p-12 text-center text-sm text-slate-500">Select at least 2 states</div>
            )}
        </div>
    );
}
