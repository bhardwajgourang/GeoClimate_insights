import React from 'react';
import {
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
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
}

const MONTHS = [
    'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
];

export const ClimatologyChart: React.FC<Props> = ({ data }) => {
    // Merge T2M and PRECTOTCORR arrays into a chart-friendly format
    const chartData = data.map((d) => ({
        name: MONTHS[d.month - 1],
        Temp: d.T2M,
        Precip: d.PRECTOTCORR
    }));

    return (
        <div className="h-[400px] w-full bg-white p-4 rounded-xl shadow-sm border border-slate-100">
            <h3 className="text-lg font-semibold text-slate-800 mb-4">Climate Profile</h3>
            <ResponsiveContainer width="100%" height="100%">
                <ComposedChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="name" />
                    <YAxis yAxisId="left" label={{ value: 'Temp (°C)', angle: -90, position: 'insideLeft' }} />
                    <YAxis yAxisId="right" orientation="right" label={{ value: 'Precip (mm)', angle: 90, position: 'insideRight' }} />
                    <Tooltip />
                    <Legend />
                    <Bar yAxisId="right" dataKey="Precip" fill="#3b82f6" opacity={0.3} radius={[4, 4, 0, 0]} />
                    <Line yAxisId="left" type="monotone" dataKey="Temp" stroke="#ef4444" strokeWidth={2} dot={{ r: 4 }} />
                </ComposedChart>
            </ResponsiveContainer>
        </div>
    );
};
