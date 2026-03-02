/* API client — fetch wrapper with error handling and base URL */

const BASE_URL = '/api/v1';

async function fetchJson<T>(url: string): Promise<T> {
    const response = await fetch(`${BASE_URL}${url}`);
    if (!response.ok) {
        throw new Error(`API error: ${response.status} ${response.statusText}`);
    }
    return response.json();
}

export const api = {
    // Stats
    getOverview: () => fetchJson<import('../types').OverviewStats>('/stats/overview'),
    getYearlySpending: () => fetchJson<import('../types').YearlySpending[]>('/stats/yearly'),

    // Providers
    searchProviders: (params: Record<string, string | number>) => {
        const qs = new URLSearchParams(
            Object.entries(params).map(([k, v]) => [k, String(v)])
        ).toString();
        return fetchJson<import('../types').SearchResponse>(`/providers/search?${qs}`);
    },
    getProvider: (npi: string) =>
        fetchJson<import('../types').ProviderRiskProfile>(`/providers/${npi}`),
    getTimeline: (npi: string) =>
        fetchJson<import('../types').ProviderTimeline>(`/providers/${npi}/timeline`),
    compareProviders: (npis: string[]) =>
        fetchJson<import('../types').ProviderRiskProfile[]>(`/providers/compare?npis=${npis.join(',')}`),

    // Watchlist
    getWatchlist: (params: Record<string, string | number> = {}) => {
        const qs = new URLSearchParams(
            Object.entries(params).map(([k, v]) => [k, String(v)])
        ).toString();
        return fetchJson<import('../types').WatchlistResponse>(`/watchlist?${qs}`);
    },

    // Codes
    getCodes: () => fetchJson<import('../types').CodeStats[]>('/codes'),
    getCode: (code: string) => fetchJson<import('../types').CodeStats>(`/codes/${code}`),
    getCodeTopProviders: (code: string) => fetchJson<import('../types').CodeTopProvider[]>(`/codes/${code}/top-providers`),

    // States
    getStates: () => fetchJson<import('../types').StateSummary[]>('/states'),
    getState: (code: string) => fetchJson<import('../types').StateSummary>(`/states/${code}`),
    getStateProviders: (code: string) =>
        fetchJson<import('../types').SearchResponse>(`/states/${code}/providers`),
};
