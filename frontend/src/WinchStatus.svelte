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
  });
</script>

<div class="winch-status">
  <h2>Winch Status</h2>
  <p>State: {status.state}</p>
  <p>Busy: {status.is_busy ? 'Yes' : 'No'}</p>
  <button on:click={fetchStatus}>Refresh Status</button>
</div>

<style>
  .winch-status {
    margin: 20px;
    padding: 10px;
    border: 1px solid #ccc;
    border-radius: 5px;
  }
  button {
    margin-top: 10px;
    padding: 10px;
    cursor: pointer;
  }
</style>
