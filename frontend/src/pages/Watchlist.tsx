import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { api } from '../api/client';
import type { ProviderSummary } from '../types';
import RiskBadge from '../components/ui/RiskBadge';
import LoadingSkeleton from '../components/shared/LoadingSkeleton';
import { formatCurrency } from '../utils/formatters';

export default function Watchlist() {
    const [searchParams] = useSearchParams();
    const [providers, setProviders] = useState<ProviderSummary[]>([]);
    const [total, setTotal] = useState(0);
    const [riskLevel, setRiskLevel] = useState('CRITICAL,HIGH');
    const [stateFilter, setStateFilter] = useState(searchParams.get('state')?.toUpperCase() || '');
    const [page, setPage] = useState(1);
    const [loading, setLoading] = useState(true);
    const limit = 50;

    useEffect(() => {
        setLoading(true);
        const params: Record<string, string | number> = { limit, offset: (page - 1) * limit };
        if (riskLevel) params.risk_level = riskLevel;
        if (stateFilter) params.state = stateFilter;

        api.getWatchlist(params).then((data) => {
            setProviders(data.providers);
            setTotal(data.total);
            setLoading(false);
        }).catch(() => setLoading(false));
    }, [riskLevel, stateFilter, page]);

    const totalPages = Math.ceil(total / limit);

    return (
        <div className="mx-auto max-w-7xl p-6 space-y-6">
            <div className="flex items-center justify-between flex-wrap gap-4">
                <div>
                    <h1 className="text-2xl font-bold text-white">Risk Watchlist</h1>
                    <p className="text-sm text-slate-400">Providers with risk score ≥ 50, sorted by risk</p>
                </div>
                <a
                    href="/api/v1/export/watchlist.csv"
                    className="rounded-lg border border-slate-600 px-4 py-2 text-sm text-slate-300 hover:border-green-500 hover:text-green-400 transition-colors"
                >
                    📥 Export CSV
                </a>
            </div>

            {/* Filters */}
            <div className="flex gap-3 flex-wrap">
                {[
                    { val: '', label: 'All Flagged (≥ 50)' },
                    { val: 'CRITICAL,HIGH', label: 'Critical + High' },
                    { val: 'CRITICAL', label: 'CRITICAL' },
                    { val: 'HIGH', label: 'HIGH' },
                    { val: 'MEDIUM', label: 'MEDIUM' }
                ].map(({ val, label }) => (
                    <button
                        key={label}
                        onClick={() => { setRiskLevel(val); setPage(1); }}
                        className={`rounded-full px-4 py-1.5 text-sm font-medium transition-colors ${riskLevel === val
                            ? 'bg-blue-600 text-white'
                            : 'border border-slate-600 text-slate-400 hover:bg-slate-800'
                            }`}
                    >
                        {label}
                    </button>
                ))}
                <input
                    type="text"
                    value={stateFilter}
                    onChange={(e) => { setStateFilter(e.target.value.toUpperCase().slice(0, 2)); setPage(1); }}
                    placeholder="State"
                    className="w-20 rounded-full border border-slate-600 bg-slate-800 px-3 py-1.5 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none text-center"
                />
            </div>

            <p className="text-xs text-slate-500">{total.toLocaleString()} providers found</p>

            {loading ? (
                <LoadingSkeleton rows={10} />
            ) : (
                <div className="glass-card overflow-x-auto">
                    <table className="data-table">
                        <thead>
                            <tr>
                                <th>Risk</th>
                                <th>Provider</th>
                                <th>State</th>
                                <th>Specialty</th>
                                <th>Flags</th>
                                <th className="text-right">Total Paid</th>
                            </tr>
                        </thead>
                        <tbody>
                            {providers.map((p) => (
                                <tr key={p.npi}>
                                    <td><RiskBadge level={p.risk_level} score={Math.round(p.risk_score)} /></td>
                                    <td>
                                        <Link to={`/provider/${p.npi}`} className="font-medium text-white hover:text-blue-400">
                                            {p.provider_name || p.npi}
                                        </Link>
                                        <div className="text-xs text-slate-500">NPI: {p.npi}</div>
                                    </td>
                                    <td className="text-slate-400">{p.state}</td>
                                    <td className="text-sm text-slate-400 max-w-[150px] truncate">{p.specialty}</td>
                                    <td className="text-slate-400">{p.stat_flag_count}</td>
                                    <td className="text-right font-mono text-slate-300">{formatCurrency(p.total_paid)}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}

            {totalPages > 1 && (
                <div className="flex items-center justify-center gap-2">
                    <button onClick={() => setPage(Math.max(1, page - 1))} disabled={page === 1} className="rounded-lg border border-slate-600 px-3 py-1.5 text-sm text-slate-400 hover:bg-slate-800 disabled:opacity-50">← Previous</button>
                    <span className="text-sm text-slate-400">Page {page} of {totalPages}</span>
                    <button onClick={() => setPage(Math.min(totalPages, page + 1))} disabled={page === totalPages} className="rounded-lg border border-slate-600 px-3 py-1.5 text-sm text-slate-400 hover:bg-slate-800 disabled:opacity-50">Next →</button>
                </div>
            )}
        </div>
    );
}
