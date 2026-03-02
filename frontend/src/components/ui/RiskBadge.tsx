import { getRiskBgClass } from '../../utils/colors';

interface RiskBadgeProps {
    level: string;
    score?: number;
    size?: 'sm' | 'md' | 'lg';
}

export default function RiskBadge({ level, score, size = 'sm' }: RiskBadgeProps) {
    const sizeClasses = {
        sm: 'px-2 py-0.5 text-xs',
        md: 'px-3 py-1 text-sm',
        lg: 'px-4 py-1.5 text-base',
    };

    return (
        <span
            className={`inline-flex items-center gap-1.5 rounded-full font-semibold ${getRiskBgClass(level)} ${sizeClasses[size]} ${level === 'CRITICAL' ? 'pulse-critical' : ''}`}
        >
            {score !== undefined && <span>{score}</span>}
            <span>{level}</span>
        </span>
    );
}
