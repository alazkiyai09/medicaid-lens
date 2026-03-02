export default function Footer() {
    return (
        <footer className="mt-auto border-t border-slate-700/50 bg-slate-900/80 py-8">
            <div className="mx-auto max-w-7xl px-4">
                <div className="flex flex-col items-center gap-4 md:flex-row md:justify-between">
                    <div className="text-center md:text-left">
                        <p className="text-sm font-semibold text-slate-300">MedicaidLens</p>
                        <p className="text-xs text-slate-500">
                            Making $1 trillion in public healthcare spending explorable by everyone.
                        </p>
                    </div>
                    <div className="flex gap-6 text-xs text-slate-500">
                        <a href="/methodology" className="hover:text-blue-400 transition-colors">Methodology</a>
                        <a href="/docs" target="_blank" className="hover:text-blue-400 transition-colors">API</a>
                        <a href="https://github.com/alazkiyai09/medicaid-lens" target="_blank" className="hover:text-blue-400 transition-colors">GitHub</a>
                    </div>
                </div>
                <p className="mt-4 text-center text-xs text-slate-600">
                    Data source: HHS Medicaid Provider Spending. Risk scores are ML-generated estimates, not legal determinations.
                </p>
            </div>
        </footer>
    );
}
