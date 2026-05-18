import axios from 'axios';

const API = axios.create({ baseURL: 'http://localhost:8000' });

export const submitClaim = (data) => API.post('/claims/', data);
export const listClaims = (params) => API.get('/claims/', { params });
export const getClaim = (id) => API.get(`/claims/${id}`);
export const getClaimByNumber = (num) => API.get(`/claims/number/${num}`);
export const updateStatus = (id, status) => API.patch(`/claims/${id}/status`, { status });
export const reanalyzeClaim = (id) => API.post(`/claims/${id}/reanalyze`);
export const getStats = () => API.get('/claims/stats');
