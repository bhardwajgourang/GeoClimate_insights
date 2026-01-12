import React, { useState, useEffect } from 'react';
import { Search } from 'lucide-react';
import { api } from '../lib/api';

interface Station {
    id: number;
    name: string;
    latitude: number;
    longitude: number;
}

interface Props {
    onSelectStation: (station: Station) => void;
    selectedId: number;
}

export const StationSearch: React.FC<Props> = ({ onSelectStation, selectedId }) => {
    const [stations, setStations] = useState<Station[]>([]);
    const [search, setSearch] = useState('');

    useEffect(() => {
        // Fetch all stations for the list
        api.get('/stations')
            .then((res) => setStations(res.data))
            .catch((err) => console.error(err));
    }, []);

    const filtered = stations.filter(s =>
        s.name.toLowerCase().includes(search.toLowerCase())
    );

    return (
        <div className="bg-white p-4 rounded-xl border border-slate-100 shadow-sm">
            <h3 className="text-sm font-semibold text-slate-500 mb-3 uppercase tracking-wider">Select Location</h3>

            <div className="relative mb-3">
                <Search className="absolute left-3 top-2.5 text-slate-400" size={16} />
                <input
                    type="text"
                    placeholder="Search city..."
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg pl-9 pr-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-100"
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                />
            </div>

            <div className="space-y-1 max-h-[200px] overflow-y-auto">
                {filtered.map((station) => (
                    <button
                        key={station.id}
                        onClick={() => onSelectStation(station)}
                        className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors flex items-center justify-between group ${selectedId === station.id
                                ? 'bg-blue-50 text-blue-700 font-medium'
                                : 'text-slate-600 hover:bg-slate-50'
                            }`}
                    >
                        <span>{station.name}</span>
                        {selectedId === station.id && <span className="w-2 h-2 rounded-full bg-blue-500"></span>}
                    </button>
                ))}
            </div>
        </div>
    );
};
