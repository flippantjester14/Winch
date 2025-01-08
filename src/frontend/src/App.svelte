<script>
  import { onMount, onDestroy } from 'svelte';
  import CommandButtons from './CommandButtons.svelte';
  import WinchStatus from './WinchStatus.svelte';
  import VideoStream from './VideoStream.svelte';
  import api from './api.js';

  let status = {
    state: '',
    rangefinder: '',
    home: '',
    motor_rotation: '',
    winch_pos: '',
    motor_lock: '',
    delivery_distance: '',
    pickup_distance: '',
    isActive: false,
    version: ''
  };
  let intervalId;

  async function fetchStatus() {
    try {
      const response = await api.get('/winch/status');
      status = {
        state: response.data.STATE,
        rangefinder: response.data['RANGEFINDER (cm)'],
        home: response.data.HOME,
        motor_rotation: response.data['MOTOR ROTATION'],
        winch_pos: response.data['WINCH POS (cm)'],
        motor_lock: response.data['MOTOR LOCK'],
        delivery_distance: response.data['DELIVERY DISTANCE (cm)'],
        pickup_distance: response.data['PICKUP DISTANCE (cm)'],
        isActive: response.data.isActive || true,
        version: response.data.VERSION
      };
    } catch (error) {
      console.error('Error fetching status', error);
    }
  }

  function startPolling() {
    fetchStatus(); // Fetch immediately on mount
    intervalId = setInterval(fetchStatus, 100); // Poll every 100ms
  }

  function stopPolling() {
    if (intervalId) {
      clearInterval(intervalId);
    }
  }

  onMount(() => {
    startPolling();
  });

  onDestroy(() => {
    stopPolling();
  });
</script>

<main class="container">
  <div class="header">
    <img src="Redwing_logo.jpeg" alt="RedWing Logo" class="logo" />
    <h1 class="title">RedWing Winch Controller</h1>
  </div>
  <div class="card">
    <div class="layout">
      <div class="controls-column">
        <CommandButtons {status} />
        <WinchStatus {status} />
      </div>
      <div class="video-column">
        <VideoStream />
      </div>
    </div>
  </div>
</main>

<style>
  :global(body) {
    background-color: #1a1a1a;
    font-family: Arial, sans-serif;
    color: #ffffff;
    margin: 0;
    padding: 0;
  }
  .container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 1rem;
  }
  .header {
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 1rem;
  }
  .logo {
    width: 50px;
    height: 50px;
    margin-right: 1rem;
    object-fit: contain;
  }
  .title {
    color: #ffffff;
    font-size: 1.5rem;
  }
  .card {
    background-color: #242424;
    border-radius: 0.5rem;
    padding: 1.5rem;
  }
  .layout {
    display: grid;
    gap: 1.5rem;
  }
  @media (min-width: 1024px) {
    .layout {
      grid-template-columns: 1fr 400px;
    }
  }
  .controls-column {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
  }
</style>
