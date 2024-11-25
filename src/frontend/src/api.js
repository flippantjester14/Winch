// src/api.js
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://10.42.0.1:5000/api',  // Ensure this matches your backend URL
});

export default api;

