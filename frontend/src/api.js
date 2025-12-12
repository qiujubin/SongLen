import axios from 'axios';

const api = axios.create({
    baseURL: 'http://localhost:4125',
});

export default api;