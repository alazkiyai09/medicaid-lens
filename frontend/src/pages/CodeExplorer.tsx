import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Link } from 'react-router-dom';
import { api } from '../api/client';
import type { CodeStats, CodeTopProvider } from '../types';
import RiskBadge from '../components/ui/RiskBadge';
import LoadingSkeleton from '../components/shared/LoadingSkeleton';
import { formatCurrency, formatNumber } from '../utils/formatters';
import { CHART_COLORS } from '../utils/colors';

export default function CodeExplorer() {
    const [codes, setCodes] = useState<CodeStats[]>([]);
    const [selected, setSelected] = useState<CodeStats | null>(null);
    const [topProviders, setTopProviders] = useState<CodeTopProvider[]>([]);
    const [search, setSearch] = useState('');
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        api.getCodes().then((data) => {
            setCodes(data);
            setLoading(false);
        }).catch(() => setLoading(false));
    }, []);

    const handleSelect = (code: string) => {
        api.getCode(code).then(setSelected).catch(() => { });
        api.getCodeTopProviders(code).then(setTopProviders).catch(() => { });
    };

    const filtered = codes.filter(c =>
        c.hcpcs_code.toLowerCase().includes(search.toLowerCase()) ||
        c.description.toLowerCase().includes(search.toLowerCase())
    );

    if (loading) return <div className="mx-auto max-w-7xl p-6"><LoadingSkeleton rows={8} /></div>;

    return (
        <div className="mx-auto max-w-7xl p-6 space-y-6">
            <h1 className="text-2xl font-bold text-white">Procedure Code Explorer</h1>
            <p className="text-sm text-slate-400">Explore billing patterns and outliers for HCPCS procedure codes</p>

            {/* Search */}
            <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search by code or description..."
                className="w-full max-w-md rounded-lg border border-slate-600 bg-slate-800 px-4 py-2 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none"
            />

            <div className="grid gap-6 lg:grid-cols-3">
                {/* Code List */}
                <div className="lg:col-span-1 glass-card p-4 max-h-[600px] overflow-y-auto">
                    {filtered.map((c) => (
                        <button
                            key={c.hcpcs_code}
                            onClick={() => handleSelect(c.hcpcs_code)}
                            className={`w-full text-left rounded-lg p-3 mb-1 transition-colors ${selected?.hcpcs_code === c.hcpcs_code
                                ? 'bg-blue-600/20 border border-blue-500/30'
                                : 'hover:bg-slate-800'
                                }`}
                        >
                            <span className="font-mono text-sm font-bold text-white">{c.hcpcs_code}</span>
                            <p className="text-xs text-slate-400 mt-0.5 truncate">{c.description}</p>
                            <p className="text-xs text-slate-500 mt-0.5">{formatCurrency(c.total_paid)} · {formatNumber(c.total_providers)} providers</p>
                        </button>
                    ))}
                </div>

                {/* Code Detail */}
                <div className="lg:col-span-2 space-y-4">
                    {selected ? (
                        <>
                            <div className="glass-card p-6">
                                <h2 className="text-xl font-bold text-white">{selected.hcpcs_code}</h2>
                                <p className="text-sm text-slate-400 mt-1">{selected.description}</p>
                                <div className="mt-4 grid grid-cols-3 gap-4 text-center">
                                    <div><p className="text-xs text-slate-500">Providers</p><p className="text-xl font-bold text-white">{formatNumber(selected.total_providers)}</p></div>
                                    <div><p className="text-xs text-slate-500">Total Paid</p><p className="text-xl font-bold text-white">{formatCurrency(selected.total_paid)}</p></div>
                                    <div><p className="text-xs text-slate-500">Mean Cost</p><p className="text-xl font-bold text-white">{formatCurrency(selected.mean_cost_per_claim)}</p></div>
                                </div>
                            </div>

                            {/* Distribution Chart */}
                            <div className="glass-card p-6">
                                <h3 className="mb-3 text-lg font-semibold text-white">Cost Distribution (Percentiles)</h3>
                                <ResponsiveContainer width="100%" height={250}>
                                    <BarChart data={[
                                        { label: 'P10', value: selected.p10 },
                                        { label: 'P25', value: selected.p25 },
                                        { label: 'P50', value: selected.p50 },
                                        { label: 'P75', value: selected.p75 },
                                        { label: 'P90', value: selected.p90 },
                                        { label: 'P95', value: selected.p95 },
                                        { label: 'P99', value: selected.p99 },
                                    ]}>
                                        <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                                        <XAxis dataKey="label" stroke={CHART_COLORS.text} fontSize={12} />
                                        <YAxis stroke={CHART_COLORS.text} fontSize={12} tickFormatter={formatCurrency} />
                                        <Tooltip
                                            contentStyle={{ background: '#1E293B', border: '1px solid #334155', borderRadius: 8 }}
                                            formatter={(v: any) => [formatCurrency(v), 'Cost/Claim']}
                                        />
                                        <Bar dataKey="value" fill={CHART_COLORS.primary} radius={[6, 6, 0, 0]} />
                                    </BarChart>
                                </ResponsiveContainer>
                            </div>

                            {/* Top Providers Table */}
                            {topProviders.length > 0 && (
                                <div className="glass-card p-6">
                                    <h3 className="mb-4 text-lg font-semibold text-white">Top Rendering Providers</h3>
                                    <div className="overflow-x-auto">
                                        <table className="data-table">
                                            <thead>
                                                <tr>
                                                    <th>Risk</th>
                                                    <th>Provider</th>
                                                    <th>State</th>
                                                    <th className="text-right">Total Paid</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {topProviders.map((p) => (
                                                    <tr key={p.npi}>
                                                        <td><RiskBadge level={p.risk_score >= 90 ? 'CRITICAL' : p.risk_score >= 75 ? 'HIGH' : p.risk_score >= 50 ? 'MEDIUM' : 'MINIMAL'} score={Math.round(p.risk_score)} /></td>
                                                        <td>
                                                            <Link to={`/provider/${p.npi}`} className="font-medium text-white hover:text-blue-400">
                                                                {p.provider_name || p.npi}
                                                            </Link>
                                                        </td>
                                                        <td className="text-slate-400">{p.state}</td>
                                                        <td className="text-right font-mono text-slate-300">{formatCurrency(p.total_paid)}</td>
                                                    </tr>
                                                ))}
                                            </tbody>
                                        </table>
                                    </div>
                                </div>
                            )}
                        </>
                    ) : (
                        <div className="glass-card p-12 flex items-center justify-center text-sm text-slate-500">
                            Select a code from the list to view details
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
