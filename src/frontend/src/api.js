// src/api.js
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://192.168.0.157:5000/api',  // Ensure this matches your backend URL
});

export default api;

