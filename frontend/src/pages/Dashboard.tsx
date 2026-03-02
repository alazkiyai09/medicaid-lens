import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { api } from '../api/client';
import type { OverviewStats, YearlySpending, ProviderSummary } from '../types';
import StatCard from '../components/ui/StatCard';
import RiskBadge from '../components/ui/RiskBadge';
import LoadingSkeleton from '../components/shared/LoadingSkeleton';
import { formatCurrency, formatNumber } from '../utils/formatters';
import { CHART_COLORS } from '../utils/colors';

export default function Dashboard() {
    const [overview, setOverview] = useState<OverviewStats | null>(null);
    const [yearly, setYearly] = useState<YearlySpending[]>([]);
    const [topFlagged, setTopFlagged] = useState<ProviderSummary[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        Promise.all([
            api.getOverview(),
            api.getYearlySpending(),
            api.getWatchlist({ limit: 10 }),
        ]).then(([ov, yr, wl]) => {
            setOverview(ov);
            setYearly(yr);
            setTopFlagged(wl.providers);
            setLoading(false);
        }).catch(() => setLoading(false));
    }, []);

    if (loading) return <div className="mx-auto max-w-7xl p-6"><LoadingSkeleton rows={8} /></div>;

    return (
        <div className="mx-auto max-w-7xl p-6 space-y-8">
            {/* Hero */}
            <div className="text-center">
                <h1 className="text-4xl font-extrabold bg-gradient-to-r from-blue-400 via-violet-400 to-cyan-400 bg-clip-text text-transparent">
                    MedicaidLens
                </h1>
                <p className="mt-2 text-lg text-slate-400">
                    Making $1 trillion in public healthcare spending explorable by everyone.
                </p>
            </div>

            {/* Stat Cards */}
            {overview && (
                <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
                    <StatCard label="Total Paid" value={formatCurrency(overview.total_paid)} icon="💰" />
                    <StatCard label="Providers" value={formatNumber(overview.total_providers)} icon="🏥" />
                    <StatCard label="Flagged" value={formatNumber(overview.flagged_providers)} subtitle="Risk ≥ 50" icon="⚠️" />
                    <StatCard label="Critical" value={formatNumber(overview.critical_providers)} subtitle="Risk ≥ 90" icon="🚨" />
                </div>
            )}

            {/* Charts Row */}
            <div className="grid gap-6 md:grid-cols-2">
                {/* Yearly Spending */}
                <div className="glass-card p-6">
                    <h2 className="mb-4 text-lg font-semibold text-white">Total Spending by Year</h2>
                    <ResponsiveContainer width="100%" height={280}>
                        <AreaChart data={yearly}>
                            <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                            <XAxis dataKey="year" stroke={CHART_COLORS.text} fontSize={12} />
                            <YAxis stroke={CHART_COLORS.text} fontSize={12} tickFormatter={(v) => formatCurrency(v)} />
                            <Tooltip
                                contentStyle={{ background: '#1E293B', border: '1px solid #334155', borderRadius: 8 }}
                                labelStyle={{ color: '#E2E8F0' }}
                                formatter={(value: any) => [formatCurrency(value), 'Total Paid']}
                            />
                            <defs>
                                <linearGradient id="colorPaid" x1="0" y1="0" x2="0" y2="1">
                                    <stop offset="5%" stopColor={CHART_COLORS.primary} stopOpacity={0.3} />
                                    <stop offset="95%" stopColor={CHART_COLORS.primary} stopOpacity={0} />
                                </linearGradient>
                            </defs>
                            <Area type="monotone" dataKey="total_paid" stroke={CHART_COLORS.primary} fill="url(#colorPaid)" strokeWidth={2} />
                        </AreaChart>
                    </ResponsiveContainer>
                </div>

                {/* Risk Distribution */}
                {overview && (
                    <div className="glass-card p-6">
                        <h2 className="mb-4 text-lg font-semibold text-white">Risk Distribution</h2>
                        <ResponsiveContainer width="100%" height={280}>
                            <BarChart data={[
                                { level: 'Critical', count: overview.critical_providers, fill: '#DC2626' },
                                { level: 'High', count: overview.high_providers, fill: '#EA580C' },
                                { level: 'Medium', count: overview.medium_providers, fill: '#CA8A04' },
                            ]}>
                                <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                                <XAxis dataKey="level" stroke={CHART_COLORS.text} fontSize={12} />
                                <YAxis stroke={CHART_COLORS.text} fontSize={12} />
                                <Tooltip
                                    contentStyle={{ background: '#1E293B', border: '1px solid #334155', borderRadius: 8 }}
                                    labelStyle={{ color: '#E2E8F0' }}
                                />
                                <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                                    {[
                                        { level: 'Critical', count: overview.critical_providers, fill: '#DC2626' },
                                        { level: 'High', count: overview.high_providers, fill: '#EA580C' },
                                        { level: 'Medium', count: overview.medium_providers, fill: '#CA8A04' },
                                    ].map((entry, index) => (
                                        <rect key={`cell-${index}`} fill={entry.fill} />
                                    ))}
                                </Bar>
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                )}
            </div>

            {/* Top Flagged Providers */}
            <div className="glass-card p-6">
                <div className="mb-4 flex items-center justify-between">
                    <h2 className="text-lg font-semibold text-white">Top Flagged Providers</h2>
                    <Link to="/watchlist" className="text-sm text-blue-400 hover:text-blue-300">
                        View Full Watchlist →
                    </Link>
                </div>
                <div className="overflow-x-auto">
                    <table className="data-table">
                        <thead>
                            <tr>
                                <th>Risk</th>
                                <th>Provider</th>
                                <th>State</th>
                                <th>Specialty</th>
                                <th className="text-right">Total Paid</th>
                            </tr>
                        </thead>
                        <tbody>
                            {topFlagged.map((p) => (
                                <tr key={p.npi} className="cursor-pointer" onClick={() => window.location.href = `/provider/${p.npi}`}>
                                    <td><RiskBadge level={p.risk_level} score={Math.round(p.risk_score)} /></td>
                                    <td>
                                        <Link to={`/provider/${p.npi}`} className="font-medium text-white hover:text-blue-400">
                                            {p.provider_name || p.npi}
                                        </Link>
                                    </td>
                                    <td className="text-slate-400">{p.state}</td>
                                    <td className="text-slate-400 text-sm">{p.specialty}</td>
                                    <td className="text-right font-mono text-slate-300">{formatCurrency(p.total_paid)}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}
