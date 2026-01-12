import axios from 'axios';

// Create an Axios instance with default config
export const api = axios.create({
    baseURL: '/api', // Proxy in vite.config.ts will handle this
    headers: {
        'Content-Type': 'application/json',
    },
});

// Response interceptor for error handling
api.interceptors.response.use(
    (response) => response,
    (error) => {
        console.error('API Error:', error);
        return Promise.reject(error);
    }
);
