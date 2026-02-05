import axios from 'axios';

const getBaseURL = () => {
  const currentHost = window.location.hostname;
  const currentPort = window.location.port;
  const apiPort = '5000'; 

  // If accessed via IP address, use that IP for API calls
  if (/^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$/.test(currentHost)) {
    return `http://${currentHost}:${apiPort}/api`;
  }
  
  // If accessed via a hostname (like Tailscale hostname), use that for API calls
  return `http://${currentHost}:${apiPort}/api`;
};

const api = axios.create({
  baseURL: getBaseURL(),
});

export default api;