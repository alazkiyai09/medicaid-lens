import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { api } from '../api/client';
import type { ProviderSummary } from '../types';
import RiskBadge from '../components/ui/RiskBadge';
import LoadingSkeleton from '../components/shared/LoadingSkeleton';
import { formatCurrency } from '../utils/formatters';

export default function Search() {
    const [searchParams, setSearchParams] = useSearchParams();
    const [query, setQuery] = useState(searchParams.get('q') || '');
    const [state, setState] = useState(searchParams.get('state') || '');
    const [minRisk, setMinRisk] = useState(Number(searchParams.get('min_risk') || 0));
    const [providers, setProviders] = useState<ProviderSummary[]>([]);
    const [total, setTotal] = useState(0);
    const [page, setPage] = useState(1);
    const [loading, setLoading] = useState(true);
    const limit = 25;

    useEffect(() => {
        setLoading(true);
        const params: Record<string, string | number> = {
            limit,
            offset: (page - 1) * limit,
            min_risk: minRisk,
        };
        if (state) params.state = state;
        if (query) params.specialty = query;

        api.searchProviders(params).then((data) => {
            setProviders(data.providers);
            setTotal(data.total);
            setLoading(false);
        }).catch(() => setLoading(false));
    }, [query, state, minRisk, page]);

    const handleSearch = () => {
        setPage(1);
        const newParams: Record<string, string> = {};
        if (query) newParams.q = query;
        if (state) newParams.state = state;
        if (minRisk > 0) newParams.min_risk = String(minRisk);
        setSearchParams(newParams);
    };

    const totalPages = Math.ceil(total / limit);

    return (
        <div className="mx-auto max-w-7xl p-6 space-y-6">
            <h1 className="text-2xl font-bold text-white">Search Providers</h1>

            {/* Filters */}
            <div className="glass-card p-4 flex flex-wrap gap-3 items-end">
                <div className="flex-1 min-w-[200px]">
                    <label className="text-xs text-slate-400 block mb-1">Specialty</label>
                    <input
                        type="text"
                        value={query}
                        onChange={(e) => setQuery(e.target.value)}
                        onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                        placeholder="e.g. Home Health, Primary Care..."
                        className="w-full rounded-lg border border-slate-600 bg-slate-800 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none"
                    />
                </div>
                <div className="w-24">
                    <label className="text-xs text-slate-400 block mb-1">State</label>
                    <input
                        type="text"
                        value={state}
                        onChange={(e) => setState(e.target.value.toUpperCase().slice(0, 2))}
                        placeholder="NY"
                        className="w-full rounded-lg border border-slate-600 bg-slate-800 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none"
                    />
                </div>
                <div className="w-36">
                    <label className="text-xs text-slate-400 block mb-1">Min Risk: {minRisk}</label>
                    <input
                        type="range"
                        min={0}
                        max={100}
                        value={minRisk}
                        onChange={(e) => setMinRisk(Number(e.target.value))}
                        className="w-full accent-blue-500"
                    />
                </div>
                <button
                    onClick={handleSearch}
                    className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-500 transition-colors"
                >
                    Search
                </button>
            </div>

            {/* Results count */}
            <p className="text-sm text-slate-400">
                Showing {(page - 1) * limit + 1}–{Math.min(page * limit, total)} of {total.toLocaleString()} results
            </p>

            {/* Results Table */}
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
                                        <div className="text-xs text-slate-500 mt-0.5">NPI: {p.npi}</div>
                                    </td>
                                    <td className="text-slate-400">{p.state}</td>
                                    <td className="text-slate-400 text-sm max-w-[150px] truncate">{p.specialty}</td>
                                    <td className="text-slate-400">{p.stat_flag_count}</td>
                                    <td className="text-right font-mono text-slate-300">{formatCurrency(p.total_paid)}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}

            {/* Pagination */}
            {totalPages > 1 && (
                <div className="flex items-center justify-center gap-2">
                    <button
                        onClick={() => setPage(Math.max(1, page - 1))}
                        disabled={page === 1}
                        className="rounded-lg border border-slate-600 px-3 py-1.5 text-sm text-slate-400 hover:bg-slate-800 disabled:opacity-50"
                    >
                        ← Previous
                    </button>
                    <span className="text-sm text-slate-400">
                        Page {page} of {totalPages}
                    </span>
                    <button
                        onClick={() => setPage(Math.min(totalPages, page + 1))}
                        disabled={page === totalPages}
                        className="rounded-lg border border-slate-600 px-3 py-1.5 text-sm text-slate-400 hover:bg-slate-800 disabled:opacity-50"
                    >
                        Next →
                    </button>
                </div>
            )}
        </div>
    );
}
