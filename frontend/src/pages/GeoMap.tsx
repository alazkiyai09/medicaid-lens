import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api/client';
import type { StateSummary } from '../types';
import LoadingSkeleton from '../components/shared/LoadingSkeleton';
import { formatCurrency, formatNumber } from '../utils/formatters';

const VALID_STATES = new Set([
    'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'DC', 'FL', 'GA', 'HI', 'ID',
    'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD', 'MA', 'MI', 'MN', 'MS', 'MO',
    'MT', 'NE', 'NV', 'NH', 'NJ', 'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA',
    'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY',
    'PR', 'VI', 'GU', 'MP', 'AS'
]);

export default function GeoMap() {
    const [states, setStates] = useState<StateSummary[]>([]);
    const [selected, setSelected] = useState<StateSummary | null>(null);
    const [colorBy, setColorBy] = useState<'avg_risk_score' | 'total_paid' | 'flagged_providers'>('avg_risk_score');
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        api.getStates().then((data) => {
            setStates(data);
            setLoading(false);
        }).catch(() => setLoading(false));
    }, []);

    if (loading) return <div className="mx-auto max-w-7xl p-6"><LoadingSkeleton rows={8} /></div>;

    const validStatesList = states.filter(s => VALID_STATES.has(s.state.toUpperCase()));

    // Sort states geographically (roughly by longitude/latitude or just alphabetically for now)
    validStatesList.sort((a, b) => a.state.localeCompare(b.state));

    const maxVal = Math.max(...validStatesList.map(s => s[colorBy]));

    const getColor = (val: number) => {
        const ratio = maxVal > 0 ? val / maxVal : 0;
        if (colorBy === 'avg_risk_score') {
            if (ratio > 0.7) return '#DC2626';
            if (ratio > 0.5) return '#EA580C';
            if (ratio > 0.3) return '#CA8A04';
            return '#16A34A';
        }
        const intensity = Math.round(100 + ratio * 155);
        return `rgb(37, ${255 - intensity}, ${235})`;
    };

    return (
        <div className="mx-auto max-w-7xl p-6 space-y-6">
            <h1 className="text-2xl font-bold text-white">Geographic Hotspots</h1>

            {/* Color selector */}
            <div className="flex gap-3">
                {([['avg_risk_score', 'Risk Score'], ['total_paid', 'Total Paid'], ['flagged_providers', 'Flagged Count']] as const).map(([key, label]) => (
                    <button
                        key={key}
                        onClick={() => setColorBy(key)}
                        className={`rounded-full px-4 py-1.5 text-sm font-medium transition-colors ${colorBy === key ? 'bg-blue-600 text-white' : 'border border-slate-600 text-slate-400 hover:bg-slate-800'
                            }`}
                    >
                        {label}
                    </button>
                ))}
            </div>

            <div className="grid gap-6 lg:grid-cols-3">
                {/* State Grid (Map Substitute) */}
                <div className="lg:col-span-2 glass-card p-6">
                    <h2 className="mb-4 text-sm font-semibold text-slate-400">Click a state to view details</h2>
                    <div className="grid grid-cols-6 gap-2 sm:grid-cols-8 md:grid-cols-10">
                        {validStatesList.map((s) => (
                            <button
                                key={s.state}
                                onClick={() => setSelected(s)}
                                className={`group relative rounded-lg p-2 text-center transition-all hover:scale-110 hover:z-10 ${selected?.state === s.state ? 'ring-2 ring-blue-500' : ''
                                    }`}
                                style={{ backgroundColor: getColor(s[colorBy]) + '33', borderColor: getColor(s[colorBy]) }}
                                title={`${s.state}: ${colorBy === 'total_paid' ? formatCurrency(s.total_paid) : s[colorBy]}`}
                            >
                                <span className="text-xs font-bold text-white">{s.state}</span>
                            </button>
                        ))}
                    </div>
                </div>

                {/* Detail Panel */}
                <div className="glass-card p-6">
                    {selected ? (
                        <div className="space-y-4">
                            <h2 className="text-xl font-bold text-white">{selected.state}</h2>
                            <div className="space-y-3 text-sm">
                                <div className="flex justify-between"><span className="text-slate-400">Providers</span><span className="font-semibold text-white">{formatNumber(selected.total_providers)}</span></div>
                                <div className="flex justify-between"><span className="text-slate-400">Total Paid</span><span className="font-semibold text-white">{formatCurrency(selected.total_paid)}</span></div>
                                <div className="flex justify-between"><span className="text-slate-400">Flagged</span><span className="font-semibold text-orange-400">{selected.flagged_providers}</span></div>
                                <div className="flex justify-between"><span className="text-slate-400">Critical</span><span className="font-semibold text-red-400">{selected.critical_count}</span></div>
                                <div className="flex justify-between"><span className="text-slate-400">High Risk</span><span className="font-semibold text-orange-400">{selected.high_count}</span></div>
                                <div className="flex justify-between"><span className="text-slate-400">Avg Risk</span><span className="font-semibold text-white">{selected.avg_risk_score.toFixed(1)}</span></div>
                            </div>
                            {selected.top_codes.length > 0 && (
                                <div>
                                    <p className="text-xs text-slate-400 mb-1">Top Codes</p>
                                    <div className="flex flex-wrap gap-1">
                                        {selected.top_codes.map((c) => (
                                            <span key={c} className="rounded bg-slate-700 px-2 py-0.5 text-xs text-slate-300">{c}</span>
                                        ))}
                                    </div>
                                </div>
                            )}
                            <div className="pt-4 border-t border-slate-700 mt-4">
                                <Link
                                    to={`/watchlist?state=${selected.state}`}
                                    className="block w-full text-center rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-500 transition-colors"
                                >
                                    View Flagged Providers in {selected.state}
                                </Link>
                            </div>
                        </div>
                    ) : (
                        <div className="flex h-full items-center justify-center text-sm text-slate-500">
                            Click a state to view details
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
