/* Risk level → color mapping */

export function getRiskColor(level: string): string {
    switch (level.toUpperCase()) {
        case 'CRITICAL': return '#DC2626';
        case 'HIGH': return '#EA580C';
        case 'MEDIUM': return '#CA8A04';
        case 'LOW': return '#2563EB';
        case 'MINIMAL': return '#16A34A';
        default: return '#94A3B8';
    }
}

export function getRiskBgClass(level: string): string {
    switch (level.toUpperCase()) {
        case 'CRITICAL': return 'risk-critical';
        case 'HIGH': return 'risk-high';
        case 'MEDIUM': return 'risk-medium';
        case 'LOW': return 'risk-low';
        case 'MINIMAL': return 'risk-minimal';
        default: return 'bg-gray-600 text-white';
    }
}

export const CHART_COLORS = {
    primary: '#2563EB',
    secondary: '#7C3AED',
    accent: '#0891B2',
    anomaly: '#DC2626',
    grid: '#334155',
    text: '#94A3B8',
};
