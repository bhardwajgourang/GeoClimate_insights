import { useEffect, useState } from 'react';
import { api } from './lib/api';
import { DashboardLayout } from './components/DashboardLayout';
import { ClimatologyChart } from './components/ClimatologyChart';
import { StationMap } from './components/StationMap';
import { StationSearch } from './components/StationSearch';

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

function App() {
    const [data, setData] = useState<ClimatologyData[]>([]);
    const [station, setStation] = useState<Station>({ id: 1, name: "New Delhi", latitude: 28.7041, longitude: 77.1025 }); // Default
    const [loading, setLoading] = useState(true);
    const [summary, setSummary] = useState<string | null>(null);
    const [summaryLoading, setSummaryLoading] = useState(false);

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
        api.post('/summary', { station_id: station.id })
            .then((res) => setSummary(res.data.summary))
            .catch((err) => {
                console.error(err);
                setSummary("Could not generate summary.");
            })
            .finally(() => setSummaryLoading(false));

    }, [station.id]);

    const avgTemp = data.length > 0 ? (data.reduce((acc, curr) => acc + curr.T2M, 0) / 12).toFixed(1) : '-';
    const totalRain = data.length > 0 ? (data.reduce((acc, curr) => acc + curr.PRECTOTCORR, 0)).toFixed(0) : '-';

    return (
        <DashboardLayout>
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Main Chart Section */}
                <div className="lg:col-span-2 space-y-8">
                    <div className="flex items-center justify-between">
                        <h2 className="text-2xl font-bold text-slate-800">{station.name} Analysis</h2>
                        <span className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-xs font-medium">Historical 1985-2015</span>
                    </div>

                    <ClimatologyChart data={data} />

                    {/* Stats Cards Row */}
                    <div className="grid grid-cols-2 gap-4">
                        <div className="bg-white p-6 rounded-xl border border-slate-100 shadow-sm">
                            <p className="text-sm text-slate-500 mb-1">Annual Avg Temp</p>
                            <p className="text-2xl font-bold text-slate-800">
                                {loading ? '...' : `${avgTemp}°C`}
                            </p>
                        </div>
                        <div className="bg-white p-6 rounded-xl border border-slate-100 shadow-sm">
                            <p className="text-sm text-slate-500 mb-1">Total Rainfall</p>
                            <p className="text-2xl font-bold text-slate-800">
                                {loading ? '...' : `${totalRain}mm`}
                            </p>
                        </div>
                    </div>
                </div>

                {/* Sidebar Info Section */}
                <div className="space-y-6">
                    <StationSearch selectedId={station.id} onSelectStation={setStation} />

                    <StationMap lat={station.latitude} lon={station.longitude} name={station.name} />

                    <div className="bg-blue-50 p-6 rounded-xl border border-blue-100 shadow-sm">
                        <h4 className="font-semibold text-blue-900 mb-3 flex items-center gap-2">
                            ✨ AI Insight
                        </h4>
                        <div className="text-sm text-blue-800 leading-relaxed font-medium">
                            {summaryLoading ? (
                                <div className="animate-pulse space-y-2">
                                    <div className="h-4 bg-blue-200 rounded w-3/4"></div>
                                    <div className="h-4 bg-blue-200 rounded w-full"></div>
                                    <div className="h-4 bg-blue-200 rounded w-5/6"></div>
                                </div>
                            ) : (
                                <p>{summary}</p>
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </DashboardLayout>
    );
}

export default App;
