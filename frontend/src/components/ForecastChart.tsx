import React from 'react';
import {
    ComposedChart, Line, Area, XAxis, YAxis, CartesianGrid,
    Tooltip, ResponsiveContainer, ReferenceLine, Legend
} from 'recharts';

interface HistoricalPoint { year: number; value: number; }
interface ForecastPoint { year: number; value: number; lower: number; upper: number; }

interface Props {
    variable: 'T2M' | 'PRECTOTCORR';
    historical: HistoricalPoint[];
    forecast: ForecastPoint[];
}

const CustomTooltip = ({ active, payload, label }: any) => {
    if (!active || !payload?.length) return null;
    return (
        <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl p-3 shadow-lg text-sm">
            <p className="font-bold text-slate-700 dark:text-slate-200 mb-1">{label}</p>
            {payload.map((p: any) => (
                p.name !== 'band' && (
                    <p key={p.name} style={{ color: p.color }}>
                        {p.name}: {p.value != null ? Number(p.value).toFixed(1) : '—'}
                    </p>
                )
            ))}
        </div>
    );
};

export const ForecastChart: React.FC<Props> = ({ variable, historical, forecast }) => {
    const isTemp = variable === 'T2M';
    const color = isTemp ? '#ef4444' : '#3b82f6';
    const lastHistoricalYear = historical[historical.length - 1]?.year ?? 0;

    const chartData = [
        ...historical.map(d => ({ year: d.year, historical: d.value })),
        ...forecast.map(d => ({
            year: d.year,
            predicted: d.value,
            band: [d.lower, d.upper] as [number, number],
        })),
    ];

    return (
        <div className="h-[380px] w-full bg-white dark:bg-slate-800 p-6 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-700 transition-colors duration-200">
            <h3 className="text-lg font-bold text-slate-800 dark:text-slate-200 mb-1">
                {isTemp ? '🌡️ Temperature Trend & Forecast' : '🌧️ Precipitation Trend & Forecast'}
            </h3>
            <p className="text-xs text-slate-400 dark:text-slate-500 mb-4">
                Historical (1985–{lastHistoricalYear}) · Forecast to {forecast[forecast.length - 1]?.year}
            </p>
            <ResponsiveContainer width="100%" height="85%">
                <ComposedChart data={chartData} margin={{ top: 5, right: 10, left: -10, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" className="dark:stroke-slate-700" />
                    <XAxis dataKey="year" tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} interval={4} />
                    <YAxis
                        tick={{ fill: '#64748b', fontSize: 11 }}
                        axisLine={false}
                        tickLine={false}
                        label={{ value: isTemp ? '°C' : 'mm/day', angle: -90, position: 'insideLeft', fill: '#94a3b8', offset: 15 }}
                    />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '8px' }} />
                    <ReferenceLine x={lastHistoricalYear} stroke="#94a3b8" strokeDasharray="4 4" label={{ value: 'Now', fill: '#94a3b8', fontSize: 11 }} />
                    <Area dataKey="band" fill={color} fillOpacity={0.1} stroke="none" name="band" legendType="none" />
                    <Line dataKey="historical" stroke={color} strokeWidth={2} dot={false} name="Historical" connectNulls />
                    <Line dataKey="predicted" stroke={color} strokeWidth={2} strokeDasharray="5 4" dot={false} name="Forecast" connectNulls />
                </ComposedChart>
            </ResponsiveContainer>
        </div>
    );
};
