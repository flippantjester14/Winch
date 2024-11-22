<script>
  import { onMount } from 'svelte';
  import { slide } from 'svelte/transition';
  import api from './api.js';

  let distance = 0;
  let isLoading = false;
  let maintainanceOpen = false;

  async function sendCommand(command) {
    isLoading = true;
    try {
      const response = await api.post('/winch/command', { command });
      console.log('Response:', response.data);
    } catch (error) {
      console.error('Error details:', error);
    } finally {
      isLoading = false;
    }
  }

  function handleWinchUpDown(direction) {
    sendCommand(`CMD_ACTION_DELIVERY_WINCH_${direction.toUpperCase()}`);
  }
</script>

<div class="winch-controls">
  <div class="main-controls">
    <div class="distance-display">0m</div>
    <input 
      type="number" 
      bind:value={distance} 
      min="0" 
      max="100" 
      step="0.1" 
      placeholder="Meter" 
      class="meter-input" 
    />
    <button 
      on:click={() => handleWinchUpDown('up')} 
      disabled={isLoading} 
      class="control-btn arrow-btn"
    >
      ▲
    </button>
    <button 
      on:click={() => handleWinchUpDown('down')} 
      disabled={isLoading} 
      class="control-btn arrow-btn"
    >
      ▼
    </button>
    <button 
      on:click={() => sendCommand('CMD_MODE_STANDBY')} 
      disabled={isLoading} 
      class="control-btn"
    >
      Stand by
    </button>
    <button 
      on:click={() => sendCommand('CMD_MODE_PICKUP')} 
      disabled={isLoading} 
      class="control-btn"
    >
      Pickup
    </button>
    <button 
      on:click={() => sendCommand('CMD_MODE_DELIVERY')} 
      disabled={isLoading} 
      class="control-btn"
    >
      Delivery
    </button>
    <button 
      on:click={() => sendCommand('ACTIVATE')} 
      disabled={isLoading} 
      class="control-btn"
    >
      Activate
    </button>
    <button 
      on:click={() => sendCommand('CALIBRATE')} 
      disabled={isLoading} 
      class="control-btn"
    >
      Calibrate
    </button>
    <button 
      on:click={() => maintainanceOpen = !maintainanceOpen} 
      class="control-btn arrow-btn"
    >
      {maintainanceOpen ? '▲' : '▼'}
    </button>
  </div>

  <div class="stop-all">
    <button 
      on:click={() => sendCommand('STOP_ALL')} 
      disabled={isLoading} 
      class="stop-btn"
    >
      STOP ALL
    </button>
  </div>

  {#if maintainanceOpen}
    <div class="maintenance-controls" transition:slide>
      <button class="control-btn">Reset Roboclaw</button>
      <button class="control-btn">M1 OFF</button>
      <button class="control-btn">M2 OFF</button>
      <button class="control-btn">LOCK</button>
      <button class="emergency-btn">EMERGENCY REELOUT</button>
    </div>
  {/if}
</div>

<style>
  .winch-controls {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }
  .main-controls {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    justify-content: center;
    align-items: center;
  }
  .distance-display {
    background-color: #ff6b00;
    color: white;
    padding: 0.5rem 1rem;
    border-radius: 0.25rem;
    font-weight: bold;
  }
  .meter-input {
    width: 70px;
    padding: 0.5rem;
    background-color: #333;
    color: white;
    border: 2px solid #ff6b00;
    border-radius: 0.25rem;
  }
  .control-btn {
    padding: 0.5rem 1rem;
    font-size: 1em;
    cursor: pointer;
    background-color: #242424;
    color: white;
    border: 2px solid #ff6b00;
    border-radius: 0.25rem;
    min-width: 44px;
    transition: background-color 0.2s;
  }
  .control-btn:hover {
    background-color: #333;
  }
  .arrow-btn {
    padding: 0.5rem;
    min-width: 44px;
  }
  .stop-all {
    display: flex;
    justify-content: center;
    margin-top: 0.5rem;
  }
  .stop-btn {
    padding: 0.5rem 2rem;
    font-size: 1.1em;
    cursor: pointer;
    background-color: #242424;
    color: white;
    border: 2px solid #ff6b00;
    border-radius: 0.25rem;
    font-weight: bold;
    transition: background-color 0.2s;
  }
  .stop-btn:hover {
    background-color: #ff6b00;
  }
  .maintenance-controls {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    justify-content: center;
    margin-top: 0.5rem;
  }
  .emergency-btn {
    padding: 0.5rem 1rem;
    font-size: 1em;
    cursor: pointer;
    background-color: #242424;
    color: #ff6b00;
    border: 2px solid #ff6b00;
    border-radius: 0.25rem;
    font-weight: bold;
  }
  button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
</style>
