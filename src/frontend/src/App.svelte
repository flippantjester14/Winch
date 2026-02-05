<script>
  import { onMount, onDestroy } from 'svelte';
  import CommandButtons from './CommandButtons.svelte';
  import WinchStatus from './WinchStatus.svelte';
  import VideoFeed from './VideoFeed.svelte';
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
  let videoStreamUrl;

  function getVideoStreamUrl() {
    const currentHost = window.location.hostname;
    return `http://${currentHost}:8082/stream?dual_final_frames=1&extra_headers=1&advance_headers=1`;
  }

  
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
    fetchStatus();
    intervalId = setInterval(fetchStatus, 100);
  }
  
  function stopPolling() {
    if (intervalId) {
      clearInterval(intervalId);
    }
  }
  
  onMount(() => {
    startPolling();
    videoStreamUrl = getVideoStreamUrl();
  });
  
  onDestroy(() => {
    stopPolling();
  });
  </script>
  
  <main>
    <div class="header">
      <img src="Redwing_logo.jpeg" alt="RedWing Logo" class="logo" />
      <h1 class="title">RedWing Winch Controller</h1>
    </div>
    <div class="layout">
      <div class="controls-column">
        <CommandButtons {status} />
        <WinchStatus {status} />
      </div>
      <div class="video-column">
        <VideoFeed videoUrl={videoStreamUrl} />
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
      overflow: hidden;
    }
    main {
      display: flex;
      flex-direction: column;
      height: 100vh;
      padding: 1rem;
      box-sizing: border-box;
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
    .layout {
      display: flex;
      flex: 1;
      gap: 1rem;
      min-height: 0;
    }
    .controls-column {
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 1rem;
      overflow-y: auto;
    }
    .video-column {
      flex: 1;
      min-width: 0;
      aspect-ratio: 16 / 9;
      background-color: #242424;
      border-radius: 0.5rem;
      overflow: hidden;
    }
    @media (max-width: 1024px) {
      .layout {
        flex-direction: column;
      }
      .video-column {
        aspect-ratio: auto;
        height: 50vh;
      }
    }
  </style>  