import React from 'react';
import {
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    ComposedChart,
    Bar
} from 'recharts';

interface ClimatologyData {
    month: number;
    T2M: number;
    PRECTOTCORR: number;
}

interface Props {
    data: ClimatologyData[];
    metric: 'temperature' | 'precipitation';
}

const MONTHS = [
    'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
];

export const ClimatologyChart: React.FC<Props> = ({ data, metric }) => {
    const chartData = data.map((d) => ({
        name: MONTHS[d.month - 1],
        Temp: d.T2M,
        Precip: d.PRECTOTCORR
    }));

    const isTemp = metric === 'temperature';

    return (
        <div className="h-[350px] w-full bg-white dark:bg-slate-800 p-6 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-700 transition-colors duration-200">
            <h3 className="text-lg font-bold text-slate-800 dark:text-slate-200 mb-6">
                {isTemp ? 'Average Temperature' : 'Average Precipitation'}
            </h3>
            <ResponsiveContainer width="100%" height="85%">
                <ComposedChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" className="dark:stroke-slate-700" />
                    <XAxis dataKey="name" tick={{ fill: '#64748b' }} axisLine={false} tickLine={false} />
                    <YAxis
                        tick={{ fill: '#64748b' }}
                        axisLine={false}
                        tickLine={false}
                        label={{
                            value: isTemp ? 'Temp (°C)' : 'Precip (mm)',
                            angle: -90,
                            position: 'insideLeft',
                            fill: '#94a3b8',
                            offset: 10
                        }}
                    />
                    <Tooltip
                        contentStyle={{
                            borderRadius: '12px',
                            border: 'none',
                            boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1)'
                        }}
                    />
                    {isTemp ? (
                        <Line type="monotone" dataKey="Temp" stroke="#ef4444" strokeWidth={3} dot={{ r: 4, strokeWidth: 2 }} activeDot={{ r: 6 }} />
                    ) : (
                        <Bar dataKey="Precip" fill="#3b82f6" opacity={0.8} radius={[4, 4, 0, 0]} />
                    )}
                </ComposedChart>
            </ResponsiveContainer>
        </div>
    );
};
