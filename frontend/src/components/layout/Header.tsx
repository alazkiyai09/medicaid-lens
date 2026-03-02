import { Link, useLocation } from 'react-router-dom';

const NAV_ITEMS = [
    { path: '/', label: 'Dashboard' },
    { path: '/search', label: 'Search' },
    { path: '/watchlist', label: 'Watchlist' },
    { path: '/map', label: 'Map' },
    { path: '/codes', label: 'Codes' },
    { path: '/states', label: 'States' },
    { path: '/methodology', label: 'About' },
];

export default function Header() {
    const location = useLocation();

    return (
        <header className="sticky top-0 z-50 border-b border-slate-700/50 bg-slate-900/95 backdrop-blur-md">
            <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4">
                <Link to="/" className="flex items-center gap-2">
                    <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-blue-500 to-violet-600">
                        <span className="text-sm font-bold text-white">ML</span>
                    </div>
                    <span className="text-lg font-bold text-white">
                        Medicaid<span className="text-blue-400">Lens</span>
                    </span>
                </Link>

                <nav className="hidden md:flex items-center gap-1">
                    {NAV_ITEMS.map(({ path, label }) => (
                        <Link
                            key={path}
                            to={path}
                            className={`rounded-lg px-3 py-2 text-sm font-medium transition-colors ${location.pathname === path
                                    ? 'bg-blue-600/20 text-blue-400'
                                    : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                                }`}
                        >
                            {label}
                        </Link>
                    ))}
                </nav>

                <a
                    href="/docs"
                    target="_blank"
                    className="rounded-lg border border-slate-600 px-3 py-1.5 text-xs font-medium text-slate-300 transition-colors hover:border-blue-500 hover:text-blue-400"
                >
                    API Docs
                </a>
            </div>
        </header>
    );
}
