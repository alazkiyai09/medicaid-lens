import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, Cell } from 'recharts';
import { api } from '../api/client';
import type { ProviderRiskProfile, ProviderTimeline } from '../types';
import RiskBadge from '../components/ui/RiskBadge';
import LoadingSkeleton from '../components/shared/LoadingSkeleton';
import { formatCurrency } from '../utils/formatters';
import { getRiskColor, CHART_COLORS } from '../utils/colors';

function RiskGauge({ score }: { score: number }) {
    const angle = (score / 100) * 180;
    const rad = (angle * Math.PI) / 180;
    const x = 100 + 80 * Math.cos(Math.PI - rad);
    const y = 100 - 80 * Math.sin(Math.PI - rad);
    const level = score >= 90 ? 'CRITICAL' : score >= 70 ? 'HIGH' : score >= 50 ? 'MEDIUM' : score >= 30 ? 'LOW' : 'MINIMAL';

    return (
        <svg viewBox="0 0 200 120" className="w-full max-w-[250px]">
            {/* Background arc */}
            <path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="#334155" strokeWidth="12" strokeLinecap="round" />
            {/* Score arc */}
            <path
                d={`M 20 100 A 80 80 0 ${angle > 90 ? 1 : 0} 1 ${x} ${y}`}
                fill="none"
                stroke={getRiskColor(level)}
                strokeWidth="12"
                strokeLinecap="round"
            />
            {/* Score text */}
            <text x="100" y="85" textAnchor="middle" className="text-3xl font-bold" fill="white" fontSize="32">{Math.round(score)}</text>
            <text x="100" y="108" textAnchor="middle" fill={getRiskColor(level)} fontSize="12" fontWeight="600">{level}</text>
        </svg>
    );
}

export default function ProviderDetail() {
    const { npi } = useParams<{ npi: string }>();
    const [provider, setProvider] = useState<ProviderRiskProfile | null>(null);
    const [timeline, setTimeline] = useState<ProviderTimeline | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (!npi) return;
        Promise.all([
            api.getProvider(npi),
            api.getTimeline(npi).catch(() => null),
        ]).then(([p, t]) => {
            setProvider(p);
            setTimeline(t);
            setLoading(false);
        }).catch(() => setLoading(false));
    }, [npi]);

    if (loading) return <div className="mx-auto max-w-7xl p-6"><LoadingSkeleton rows={12} /></div>;
    if (!provider) return <div className="mx-auto max-w-7xl p-6 text-center text-slate-400">Provider not found</div>;

    return (
        <div className="mx-auto max-w-7xl p-6 space-y-6">
            <Link to="/search" className="text-sm text-blue-400 hover:text-blue-300">← Back to Search</Link>

            {/* Header: Profile + Risk */}
            <div className="grid gap-6 md:grid-cols-2">
                {/* Profile Card */}
                <div className="glass-card p-6">
                    <h1 className="text-xl font-bold text-white">{provider.provider_name || provider.npi}</h1>
                    <div className="mt-3 space-y-2 text-sm">
                        <div className="flex justify-between"><span className="text-slate-400">NPI</span><span className="text-white font-mono">{provider.npi}</span></div>
                        <div className="flex justify-between"><span className="text-slate-400">Type</span><span className="text-white">{provider.entity_type}</span></div>
                        <div className="flex justify-between"><span className="text-slate-400">Specialty</span><span className="text-white">{provider.taxonomy}</span></div>
                        <div className="flex justify-between"><span className="text-slate-400">Location</span><span className="text-white">{provider.city}, {provider.state}</span></div>
                        <div className="flex justify-between"><span className="text-slate-400">Total Paid</span><span className="text-white font-semibold">{formatCurrency(provider.total_paid)}</span></div>
                        <div className="flex justify-between"><span className="text-slate-400">Active Months</span><span className="text-white">{provider.active_months}</span></div>
                        <div className="flex justify-between"><span className="text-slate-400">HCPCS Codes</span><span className="text-white">{provider.unique_hcpcs_codes}</span></div>
                    </div>
                </div>

                {/* Risk Gauge */}
                <div className="glass-card p-6 flex flex-col items-center justify-center">
                    <h2 className="text-sm font-semibold uppercase text-slate-400 mb-2">Risk Score</h2>
                    <RiskGauge score={provider.risk_score} />
                    <div className="mt-4 flex gap-6 text-center text-xs">
                        <div><p className="text-slate-400">Stat Flags</p><p className="text-lg font-bold text-white">{provider.stat_flag_count}</p></div>
                        <div><p className="text-slate-400">IF Score</p><p className="text-lg font-bold text-white">{provider.ml_scores.isolation_forest.toFixed(2)}</p></div>
                        <div><p className="text-slate-400">XGB Prob</p><p className="text-lg font-bold text-white">{provider.ml_scores.xgb_probability.toFixed(2)}</p></div>
                    </div>
                </div>
            </div>

            {/* Stat Flags */}
            {provider.stat_flags.length > 0 && (
                <div className="glass-card p-6">
                    <h2 className="mb-3 text-lg font-semibold text-white">Statistical Flags</h2>
                    <div className="space-y-2">
                        {provider.stat_flags.map((flag, i) => (
                            <div key={i} className="flex items-start gap-3 rounded-lg bg-slate-800/50 p-3">
                                <RiskBadge level={flag.severity} size="sm" />
                                <div>
                                    <span className="font-semibold text-white text-sm">{flag.code}</span>
                                    <p className="text-xs text-slate-400 mt-0.5">{flag.description}</p>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* SHAP Explanation */}
            {provider.shap_top_features.length > 0 && (
                <div className="glass-card p-6">
                    <h2 className="mb-3 text-lg font-semibold text-white">SHAP Explanation</h2>
                    <p className="text-xs text-slate-500 mb-4">Why this risk score? Feature contributions:</p>
                    <ResponsiveContainer width="100%" height={200}>
                        <BarChart
                            data={provider.shap_top_features.map(f => ({
                                name: f.feature.replace(/_/g, ' '),
                                value: f.shap,
                                fill: f.shap > 0 ? '#DC2626' : '#16A34A',
                            }))}
                            layout="vertical"
                            margin={{ left: 140 }}
                        >
                            <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                            <XAxis type="number" stroke={CHART_COLORS.text} fontSize={11} />
                            <YAxis type="category" dataKey="name" stroke={CHART_COLORS.text} fontSize={11} width={130} />
                            <Tooltip
                                contentStyle={{ background: '#1E293B', border: '1px solid #334155', borderRadius: 8 }}
                                labelStyle={{ color: '#E2E8F0' }}
                            />
                            <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                                {provider.shap_top_features.map((f, i) => (
                                    <Cell key={i} fill={f.shap > 0 ? '#DC2626' : '#16A34A'} />
                                ))}
                            </Bar>
                        </BarChart>
                    </ResponsiveContainer>
                </div>
            )}

            {/* Timeline */}
            {timeline && timeline.timeline.length > 0 && (
                <div className="glass-card p-6">
                    <h2 className="mb-3 text-lg font-semibold text-white">Monthly Billing Timeline</h2>
                    <ResponsiveContainer width="100%" height={300}>
                        <AreaChart data={timeline.timeline}>
                            <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                            <XAxis dataKey="month" stroke={CHART_COLORS.text} fontSize={11} />
                            <YAxis stroke={CHART_COLORS.text} fontSize={11} tickFormatter={formatCurrency} />
                            <Tooltip
                                contentStyle={{ background: '#1E293B', border: '1px solid #334155', borderRadius: 8 }}
                                labelStyle={{ color: '#E2E8F0' }}
                                formatter={(value: any) => [formatCurrency(value), 'Total Paid']}
                            />
                            <defs>
                                <linearGradient id="timelineGrad" x1="0" y1="0" x2="0" y2="1">
                                    <stop offset="5%" stopColor={CHART_COLORS.primary} stopOpacity={0.3} />
                                    <stop offset="95%" stopColor={CHART_COLORS.primary} stopOpacity={0} />
                                </linearGradient>
                            </defs>
                            <Area type="monotone" dataKey="total_paid" stroke={CHART_COLORS.primary} fill="url(#timelineGrad)" strokeWidth={2} />
                        </AreaChart>
                    </ResponsiveContainer>
                    <div className="mt-2 flex gap-4 text-xs text-slate-500">
                        <span>🔴 = Anomaly detected</span>
                        <span>Total months: {timeline.timeline.length}</span>
                        <span>Anomalies: {timeline.timeline.filter(t => t.is_anomaly).length}</span>
                    </div>
                </div>
            )}
        </div>
    );
}
