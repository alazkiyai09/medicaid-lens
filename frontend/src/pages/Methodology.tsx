export default function Methodology() {
    return (
        <div className="mx-auto max-w-4xl p-6 space-y-8">
            <h1 className="text-3xl font-bold text-white">Methodology & Transparency</h1>
            <p className="text-slate-400">Complete transparency into how risk scores are generated.</p>

            <section className="glass-card p-6 space-y-3">
                <h2 className="text-xl font-semibold text-white">Data Source</h2>
                <p className="text-sm text-slate-300">Risk scores are computed from the <strong>HHS Medicaid Provider Utilization & Payment Data</strong>, which captures 100% of fee-for-service Medicaid claims submitted by every enrolled provider in the United States. The dataset includes billing volumes, payment amounts, procedure codes, and beneficiary counts aggregated at the provider level.</p>
                <p className="text-sm text-slate-400">Data span: 2019–2024 · 617K+ providers · $1.09T in total payments</p>
            </section>

            <section className="glass-card p-6 space-y-3">
                <h2 className="text-xl font-semibold text-white">ML Pipeline</h2>
                <p className="text-sm text-slate-300">MedicaidGuard's detection engine uses a three-model ensemble:</p>
                <div className="space-y-2 mt-3">
                    {[
                        { name: 'Isolation Forest', desc: 'Unsupervised anomaly detection. Isolates outliers by randomly partitioning features, where anomalous points require fewer splits.', weight: '30%' },
                        { name: 'Autoencoder', desc: 'Neural network trained to reconstruct normal billing patterns. High reconstruction error signals anomalous behavior.', weight: '30%' },
                        { name: 'XGBoost', desc: 'Gradient-boosted classifier trained on known fraud labels (OIG exclusion list). Provides calibrated fraud probability.', weight: '40%' },
                    ].map(m => (
                        <div key={m.name} className="rounded-lg bg-slate-800/50 p-4">
                            <div className="flex justify-between items-center">
                                <span className="font-semibold text-white">{m.name}</span>
                                <span className="text-xs bg-blue-600/20 text-blue-400 rounded px-2 py-0.5">{m.weight}</span>
                            </div>
                            <p className="text-xs text-slate-400 mt-1">{m.desc}</p>
                        </div>
                    ))}
                </div>
            </section>

            <section className="glass-card p-6 space-y-3">
                <h2 className="text-xl font-semibold text-white">38 Features</h2>
                <p className="text-sm text-slate-300">Each provider is described by 38 engineered features spanning 6 categories:</p>
                <div className="grid grid-cols-2 gap-2 mt-3 text-xs">
                    {[
                        ['Volume', 'Claims, beneficiaries, active months'],
                        ['Financial', 'Total paid, cost per claim, growth rate'],
                        ['Behavioral', 'Code concentration, billing regularity'],
                        ['Peer Comparison', 'Z-scores vs specialty/state peers'],
                        ['Temporal', 'Trend slope, acceleration, seasonal'],
                        ['External', 'OIG exclusion, entity type, multi-state'],
                    ].map(([title, desc]) => (
                        <div key={title} className="rounded bg-slate-800/50 p-3">
                            <span className="font-semibold text-white">{title}</span>
                            <p className="text-slate-400 mt-0.5">{desc}</p>
                        </div>
                    ))}
                </div>
            </section>

            <section className="glass-card p-6 space-y-3">
                <h2 className="text-xl font-semibold text-white">Explainability (SHAP)</h2>
                <p className="text-sm text-slate-300">Every risk score includes SHAP (SHapley Additive exPlanations) values showing exactly which features drove the score up or down. SHAP provides mathematically grounded, additive explanations rooted in game theory.</p>
            </section>

            <section className="glass-card p-6 space-y-3">
                <h2 className="text-xl font-semibold text-white">Statistical Rules</h2>
                <p className="text-sm text-slate-300">Independent of ML models, 13 rule-based statistical checks flag specific billing patterns:</p>
                <div className="grid grid-cols-1 gap-1 mt-3 text-xs">
                    {['SPEND_OUTLIER', 'VOLUME_OUTLIER', 'SINGLE_CODE', 'STUFFING', 'CONSISTENT_BILLING', 'CODE_COST', 'SWING', 'EXPLOSIVE_GROWTH', 'INSTANT_VOLUME', 'NEW_HIGH', 'MULTI_RATE', 'OIG_EXCLUDED', 'SERVICING_MISMATCH'].map(code => (
                        <div key={code} className="rounded bg-slate-800/30 px-3 py-1.5 font-mono text-slate-300">{code}</div>
                    ))}
                </div>
            </section>

            <section className="glass-card p-6 space-y-3">
                <h2 className="text-xl font-semibold text-white">⚠️ Disclaimer</h2>
                <p className="text-sm text-red-300">Risk scores are <strong>statistical estimates</strong>, not legal determinations of fraud. A high risk score indicates unusual billing patterns relative to peers and does not imply wrongdoing. Always investigate further before drawing conclusions.</p>
            </section>
        </div>
    );
}
