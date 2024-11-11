<script>
  import { onMount } from 'svelte';
  import api from './api.js';

  let status = {};

  async function fetchStatus() {
    try {
      const response = await api.get('/winch/status');
      status = response.data;
    } catch (error) {
      console.error('Error fetching status', error);
    }
  }

  onMount(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 5000); // Update status every 5 seconds
    return () => clearInterval(interval);
  });
</script>

<div class="winch-status">
  <h2>Winch Status</h2>
  <div class="status-grid">
    <div class="status-item">
      <span class="label">State:</span>
      <span class="value">{status.state || 'N/A'}</span>
    </div>
    <div class="status-item">
      <span class="label">Busy:</span>
      <span class="value">{status.is_busy ? 'Yes' : 'No'}</span>
    </div>
  </div>
  <button on:click={fetchStatus}>Refresh Status</button>
</div>

<style>
  .winch-status {
    margin-top: 1rem;
    padding: 1rem;
    border: 1px solid #e0e0e0;
    border-radius: 0.5rem;
    background-color: #f8f8f8;
  }
  h2 {
    margin-top: 0;
    margin-bottom: 0.5rem;
    font-size: 1.25rem;
    font-weight: bold;
  }
  .status-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.5rem;
    margin-bottom: 1rem;
  }
  .status-item {
    display: flex;
    flex-direction: column;
  }
  .label {
    font-size: 0.875rem;
    color: #666;
  }
  .value {
    font-size: 1rem;
    font-weight: bold;
  }
  button {
    width: 100%;
    padding: 0.5rem;
    font-size: 1em;
    cursor: pointer;
    background-color: #007bff;
    color: white;
    border: none;
    border-radius: 0.25rem;
  }
</style>