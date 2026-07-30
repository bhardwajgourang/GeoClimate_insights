import { useEffect, useState } from 'react';
import { api } from './lib/api';
import { DashboardLayout } from './components/DashboardLayout';
import { ClimatologyChart } from './components/ClimatologyChart';
import { StationMap } from './components/StationMap';
import { StationSearch } from './components/StationSearch';
import { ForecastChart } from './components/ForecastChart';

interface ClimatologyData {
    month: number;
    T2M: number;
    PRECTOTCORR: number;
}

interface Station {
    id: number;
    name: string;
    latitude: number;
    longitude: number;
}

interface ForecastData {
    historical: { year: number; value: number }[];
    forecast: { year: number; value: number; lower: number; upper: number }[];
}

function App() {
    const [data, setData] = useState<ClimatologyData[]>([]);
    const [station, setStation] = useState<Station>({ id: 101, name: "New Delhi", latitude: 28.6139, longitude: 77.209 });
    const [loading, setLoading] = useState(true);
    const [summary, setSummary] = useState<string | null>(null);
    const [summaryLoading, setSummaryLoading] = useState(false);
    const [showSummary, setShowSummary] = useState(false);
    const [forecastData, setForecastData] = useState<{ T2M?: ForecastData; PRECTOTCORR?: ForecastData } | null>(null);

    useEffect(() => {
        setLoading(true);
        // Fetch Climatology
        api.get(`/climatology/${station.id}`)
            .then((res) => {
                // Transform API "columnar" response to "row-based" for Recharts
                const raw = res.data.data;
                const processed = Array.from({ length: 12 }, (_, i) => ({
                    month: i + 1,
                    T2M: raw.T2M[i],
                    PRECTOTCORR: raw.PRECTOTCORR[i]
                }));
                setData(processed);
            })
            .catch((err) => console.error(err))
            .finally(() => setLoading(false));

        // Fetch AI Summary
        setSummaryLoading(true);
        setShowSummary(false);
        api.post('/summary', { station_id: station.id })
            .then((res) => setSummary(res.data.summary))
            .catch((err) => {
                console.error(err);
                setSummary("Could not generate summary.");
            })
            .finally(() => setSummaryLoading(false));

        // Fetch Forecast
        setForecastData(null);
        api.get(`/forecast/${station.id}`)
            .then((res) => setForecastData(res.data))
            .catch((err) => console.error('Forecast error:', err));

    }, [station.id]);

    const avgTemp = data.length > 0 ? (data.reduce((acc, curr) => acc + curr.T2M, 0) / 12).toFixed(1) : '-';
    const totalRain = data.length > 0 ? (data.reduce((acc, curr) => acc + curr.PRECTOTCORR, 0)).toFixed(0) : '-';

    return (
        <DashboardLayout>
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
                {/* Main Content Area (Spans 3 cols without sidebar now) */}
                <div className="lg:col-span-3 space-y-8">
                    <div className="flex items-center justify-between">
                        <h2 className="text-3xl font-extrabold text-slate-800 dark:text-white transition-colors">
                            {station.name}
                        </h2>
                        <span className="px-4 py-1.5 bg-blue-100 dark:bg-blue-900/40 text-blue-700 dark:text-blue-300 rounded-full text-xs font-bold uppercase tracking-wider transition-colors border border-blue-200 dark:border-blue-800/50">
                            Data between 1985-2015
                        </span>
                    </div>

                    {/* Stats Cards Row */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                        <div className="bg-white dark:bg-slate-800 p-6 rounded-2xl border border-slate-200 dark:border-slate-700 shadow-sm transition-colors duration-200">
                            <p className="text-sm font-semibold text-slate-500 dark:text-slate-400 mb-2 uppercase tracking-wider">Annual Avg Temp</p>
                            <p className="text-4xl font-black text-slate-800 dark:text-white tracking-tight">
                                {loading ? '...' : `${avgTemp}°C`}
                            </p>
                        </div>
                        <div className="bg-white dark:bg-slate-800 p-6 rounded-2xl border border-slate-200 dark:border-slate-700 shadow-sm transition-colors duration-200">
                            <p className="text-sm font-semibold text-slate-500 dark:text-slate-400 mb-2 uppercase tracking-wider">Total Rainfall</p>
                            <p className="text-4xl font-black text-slate-800 dark:text-white tracking-tight">
                                {loading ? '...' : `${totalRain}mm`}
                            </p>
                        </div>

                        {/* AI Insight Button Card */}
                        <div className="bg-white dark:bg-slate-800 p-6 rounded-2xl border border-slate-200 dark:border-slate-700 shadow-sm transition-colors duration-200 flex flex-col justify-center items-center">
                            <button
                                onClick={() => setShowSummary(!showSummary)}
                                disabled={summaryLoading}
                                className={`w-full py-3 px-4 rounded-xl font-bold flex items-center justify-center gap-2 transition-all ${showSummary ? 'bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300' : 'bg-blue-600 hover:bg-blue-700 text-white shadow-md hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed'}`}
                            >
                                ✨ {showSummary ? 'Hide AI Insight' : 'Get AI Insight'}
                            </button>
                        </div>
                    </div>

                    {/* Conditional AI Insight Box */}
                    {showSummary && (
                        <div className="bg-gradient-to-br from-blue-50 to-indigo-50 dark:from-slate-800 dark:to-slate-800 p-6 rounded-2xl border border-blue-200 dark:border-blue-800/50 shadow-sm transition-all duration-300 animate-in fade-in slide-in-from-top-4">
                            <h4 className="font-bold text-blue-900 dark:text-blue-400 mb-3 flex items-center gap-2 text-sm uppercase tracking-wider">
                                ✨ AI Climate Analysis
                            </h4>
                            <div className="text-slate-700 dark:text-slate-300 leading-relaxed font-medium text-lg">
                                {summaryLoading ? (
                                    <div className="animate-pulse space-y-3">
                                        <div className="h-4 bg-blue-200/60 dark:bg-slate-700 rounded w-3/4"></div>
                                        <div className="h-4 bg-blue-200/60 dark:bg-slate-700 rounded w-full"></div>
                                        <div className="h-4 bg-blue-200/60 dark:bg-slate-700 rounded w-5/6"></div>
                                    </div>
                                ) : (
                                    <p>{summary}</p>
                                )}
                            </div>
                        </div>
                    )}

                    {/* Charts Row - Split into Two */}
                    <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
                        <ClimatologyChart data={data} metric="temperature" />
                        <ClimatologyChart data={data} metric="precipitation" />
                    </div>

                    {/* Forecast Section */}
                    {forecastData && (
                        <>
                            <div className="flex items-center gap-3 pt-2">
                                <h3 className="text-xl font-bold text-slate-800 dark:text-white">ML Forecast</h3>
                                <span className="px-3 py-1 bg-violet-100 dark:bg-violet-900/40 text-violet-700 dark:text-violet-300 rounded-full text-xs font-bold uppercase tracking-wider border border-violet-200 dark:border-violet-800/50">
                                    Prophet Model · 15yr
                                </span>
                            </div>
                            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
                                {forecastData.T2M && (
                                    <ForecastChart variable="T2M" historical={forecastData.T2M.historical} forecast={forecastData.T2M.forecast} />
                                )}
                                {forecastData.PRECTOTCORR && (
                                    <ForecastChart variable="PRECTOTCORR" historical={forecastData.PRECTOTCORR.historical} forecast={forecastData.PRECTOTCORR.forecast} />
                                )}
                            </div>
                        </>
                    )}
                    {!forecastData && (
                        <p className="text-sm text-slate-400 dark:text-slate-500 text-center py-4">
                            ⏳ Forecast unavailable — run the pipeline to ingest yearly data.
                        </p>
                    )}
                </div>

                {/* Right Panel Layout (Search + Map) */}
                <div className="lg:col-span-1 space-y-6">
                    <StationSearch selectedId={station.id} onSelectStation={setStation} />

                    <div className="rounded-2xl overflow-hidden border border-slate-200 dark:border-slate-700 shadow-sm transition-colors duration-200 h-[350px]">
                        <StationMap lat={station.latitude} lon={station.longitude} name={station.name} />
                    </div>
                </div>
            </div>
        </DashboardLayout>
    );
}

export default App;
