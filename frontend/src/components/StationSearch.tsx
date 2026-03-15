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
        <div className="bg-white dark:bg-slate-800 p-6 rounded-2xl border border-slate-200 dark:border-slate-700 shadow-sm transition-colors duration-200">
            <h3 className="text-sm font-bold text-slate-500 dark:text-slate-400 mb-4 uppercase tracking-wider">Select Location</h3>

            <div className="relative mb-4">
                <Search className="absolute left-4 top-3 text-slate-400 dark:text-slate-500" size={18} />
                <input
                    type="text"
                    placeholder="Search city..."
                    className="w-full bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl pl-11 pr-4 py-3 text-sm text-slate-800 dark:text-slate-200 placeholder-slate-400 dark:placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500/50 dark:focus:ring-blue-400/50 transition-all shadow-inner"
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                />
            </div>

            <div className="space-y-1 max-h-[250px] overflow-y-auto pr-2 custom-scrollbar">
                {filtered.map((station) => (
                    <button
                        key={station.id}
                        onClick={() => onSelectStation(station)}
                        className={`w-full text-left px-4 py-3 rounded-xl text-sm transition-all flex items-center justify-between group ${selectedId === station.id
                            ? 'bg-blue-50 dark:bg-blue-900/40 text-blue-700 dark:text-blue-300 font-semibold ring-1 ring-blue-500/20'
                            : 'text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-700/50 hover:text-slate-900 dark:hover:text-slate-200'
                            }`}
                    >
                        <span>{station.name}</span>
                        {selectedId === station.id && <span className="w-2.5 h-2.5 rounded-full bg-blue-500 shadow-sm"></span>}
                    </button>
                ))}
                {filtered.length === 0 && (
                    <div className="text-center py-6 text-slate-400 dark:text-slate-500 text-sm">
                        No cities found matching "{search}"
                    </div>
                )}
            </div>
        </div>
    );
};
