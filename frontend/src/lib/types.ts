export interface Station {
    id: string;
    name: string;
    lat: number;
    lon: number;
}

export interface ClimatologyStats {
    month: number;
    avg_temp: number;
    max_temp: number;
    min_temp: number;
}

export interface HealthResponse {
    status: string;
}
