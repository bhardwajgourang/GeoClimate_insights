import React from 'react';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';

// Fix Leaflet default icon issue
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

let DefaultIcon = L.icon({
    iconUrl: icon,
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41]
});

L.Marker.prototype.options.icon = DefaultIcon;

interface Props {
    lat: number;
    lon: number;
    name: string;
}

export const StationMap: React.FC<Props> = ({ lat, lon, name }) => {
    return (
        <div className="h-[300px] w-full bg-slate-100 rounded-xl overflow-hidden shadow-sm border border-slate-200 z-0 relative">
            <MapContainer
                center={[lat, lon]}
                zoom={6}
                scrollWheelZoom={false}
                style={{ height: '100%', width: '100%' }}
            >
                <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />
                <Marker position={[lat, lon]}>
                    <Popup>
                        <div className="font-semibold">{name}</div>
                        <div className="text-xs text-slate-500">Lat: {lat}, Lon: {lon}</div>
                    </Popup>
                </Marker>
            </MapContainer>
        </div>
    );
};
