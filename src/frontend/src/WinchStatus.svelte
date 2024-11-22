<script>
  import { onMount } from 'svelte';
  import api from './api.js';

  let status = { state: '', is_busy: false };
  let isActive = false;

  async function fetchStatus() {
    try {
      const response = await api.get('/winch/status');
      status = response.data;
      isActive = response.data.isActive || true;
    } catch (error) {
      console.error('Error fetching status', error);
    }
  }

  onMount(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 5000);
    return () => clearInterval(interval);
  });
</script>

<div class="winch-status">
  <div class="status-header">
    <div class="active-indicator" class:active={isActive}></div>
    <div class="status-content">
      <p><strong>State:</strong> {status.state}</p>
      <p><strong>Busy:</strong> {status.is_busy ? 'Yes' : 'No'}</p>
    </div>
  </div>
</div>

<style>
  .winch-status {
    margin-top: 1rem;
    padding: 1rem;
    border: 2px solid #ff6b00;
    border-radius: 0.5rem;
    background-color: #242424;
  }
  .status-header {
    display: flex;
    align-items: center;
    gap: 1rem;
  }
  .active-indicator {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background-color: #333;
  }
  .active-indicator.active {
    background-color: #0ae60e;
  }
  .status-content {
    flex-grow: 1;
  }
  .status-content p {
    margin: 0.25rem 0;
    color: #ffffff;
  }
  strong {
    color: #ff6b00;
  }
</style>
