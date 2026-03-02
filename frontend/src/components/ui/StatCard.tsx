interface StatCardProps {
    label: string;
    value: string;
    subtitle?: string;
    icon?: string;
    trend?: string;
}

export default function StatCard({ label, value, subtitle, icon, trend }: StatCardProps) {
    return (
        <div className="stat-card">
            <div className="flex items-start justify-between">
                <div>
                    <p className="text-xs font-medium uppercase tracking-wider text-slate-400">{label}</p>
                    <p className="mt-1 text-2xl font-bold text-white">{value}</p>
                    {subtitle && <p className="mt-0.5 text-xs text-slate-500">{subtitle}</p>}
                </div>
                {icon && <span className="text-2xl">{icon}</span>}
            </div>
            {trend && (
                <p className="mt-2 text-xs text-emerald-400">{trend}</p>
            )}
        </div>
    );
}
