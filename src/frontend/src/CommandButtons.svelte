<script>
  import { onMount } from 'svelte';
  import { slide } from 'svelte/transition';
  import api from './api.js';

  export let status;

  let distance = 0;
  let speed = 1;
  let isLoading = false;
  let maintainanceOpen = false;
  let delivery = false;
  let pickup = false;
  let reelout = false;
  let reel = false;
  let up_press = false;
  let up_release = false;
  let down_press = false;
  let down_release = false;

  $: {
    if (status.state === 'MODE_DELIVERY') {
      delivery = true;
      pickup = false;
    } else if (status.state === 'MODE_PICKUP') {
      pickup = true;
      delivery = false;
    } 
    else if (status.state === 'MODE_REEL') {
      pickup = false;
      delivery = false;
      reel = true;
    }
    else if (status.state === 'ACTION_REEL_WINCH_DOWN_PRESS') {
      pickup = false;
      delivery = false;
      reel = true;
      up_press = false;
      up_release = false;
      down_press = true;
      down_release = false;
    } 
    else if (status.state === 'ACTION_REEL_WINCH_UP_PRESS') {
      pickup = false;
      delivery = false;
      reel = true;
      up_press = true;
      up_release = false;
      down_press = false;
      down_release = false;
    }
    else if (status.state === 'ACTION_REEL_WINCH_DOWN_RELEASE') {
      pickup = false;
      delivery = false;
      reel = true;
      up_press = false;
      up_release = false;
      down_press = false;
      down_release = true;
    }
    else if (status.state === 'ACTION_REEL_WINCH_UP_RELEASE') {
      pickup = false;
      delivery = false;
      reel = true;
      up_press = false;
      up_release = true;
      down_press = false;
      down_release = false;
    }else {
      delivery = false;
      pickup = false;
      up_press = false;
      up_release = false;
      down_press = false;
      down_release = false;
      reel =false;
    }
  }


  function handleWinchUpDown(direction, action) {
    if (delivery) {
      sendCommand(`CMD_ACTION_DELIVERY_WINCH_${direction.toUpperCase()}`);
    } else if (pickup) {
      sendCommand(`CMD_ACTION_PICKUP_WINCH_${direction.toUpperCase()}`);
    } else if (reel) {
      sendCommand(`CMD_ACTION_REEL_WINCH_${direction.toUpperCase()}_${action}`);
    }
  }


  async function sendCommand(command) {
    isLoading = true;
    if (command == 'CMD_MODE_DELIVERY') {
      delivery = true;
      pickup = false;
      reelout = false;
    }
    if (command == 'CMD_MODE_PICKUP') {
      delivery = false;
      pickup = true;
      reelout = false;
    }
    if (command == 'Emergency_Reelout') {
      delivery = false;
      pickup = false;
      reelout = true;
    }
    try {
      const response = await api.post('/winch/command', { command });
      console.log('Response:', response.data);
    } catch (error) {
      console.error('Error details:', error);
    } finally {
      isLoading = false;
    }
  }

  async function setDistance() {
    if (delivery) {
      await setDistanceForDelivery();
    } else if (pickup) {
      await setDistanceForPickup();
    } else {
      alert('Please select a mode (Delivery or Pickup) first.');
    }
  }

  async function setDistanceForDelivery() {
    isLoading = true;
    try {
      const response = await api.post('/winch/set_del_distance', { distance });
      alert(response.data.status);
    } catch (error) {
      console.error('Error setting distance for Delivery:', error);
      alert('Failed to set distance for Delivery');
    } finally {
      isLoading = false;
    }
  }

  async function setDistanceForPickup() {
    isLoading = true;
    try {
      const response = await api.post('/winch/set_pic_distance', { distance });
      alert(response.data.status);
    } catch (error) {
      console.error('Error setting distance for Pickup:', error);
      alert('Failed to set distance for Pickup');
    } finally {
      isLoading = false;
    }
  }

  async function setSpeed() {
    isLoading = true;
    try {
      const response = await api.post('/winch/set_speed', { speed });
      console.log('Speed set:', response.data);
      alert(response.data.status);
    } catch (error) {
      console.error('Error setting speed:', error);
      alert('Failed to set speed');
    } finally {
      isLoading = false;
    }
  }

  async function emergencyReelout() {
    isLoading = true;
    try {
      const response = await api.post('/winch/emergency', { command: 'Emergency_Reelout' });
      console.log('Emergency reelout:', response.data);
      alert(response.data.status);
    } catch (error) {
      console.error('Error executing emergency reelout:', error);
      alert('Failed to execute emergency reelout');
    } finally {
      isLoading = false;
    }
  }

  async function stopAll() {
    isLoading = true;
    try {
      const response = await api.post('/winch/emergency', { command: 'Stop_All' });
      console.log('STOP ALL:', response.data);
      alert(response.data.status);
    } catch (error) {
      console.error('Error executing stop all:', error);
      alert('Failed to execute stop all');
    } finally {
      isLoading = false;
    }
  }

  function setDistanceValue(newValue) {
    distance = newValue;
  }

  async function fetchRangefinderDistance() {
    try {
      const response = await api.get('/winch/status');
      console.log('Fetched Rangefinder Distance:', response.data['RANGEFINDER (cm)']);
      let new_distance = parseInt(response.data['RANGEFINDER (cm)'], 10);
      setDistanceValue(new_distance);
    } catch (error) {
      console.error('Error fetching rangefinder distance:', error);
    }
  }
</script>

<div class="winch-controls">
  <div class="main-controls">
    <div class="distance-controls">
      <input 
        type="number" 
        bind:value={distance} 
        min="0" 
        max="3500" 
        step="1" 
        placeholder="Distance (cm)" 
        class="meter-input" 
      />
      <button on:click={fetchRangefinderDistance} class="control-btn">
        Set Rangefinder Distance
      </button>
      <button on:click={setDistance} class="control-btn orange-btn">
        Set Distance
      </button>
    </div>
    <div class="speed-controls">
      <input 
        type="number" 
        bind:value={speed} 
        min="0" 
        max="3" 
        step="0.1" 
        placeholder="Speed (m/s)" 
        class="meter-input" 
      />
      <button on:click={setSpeed} class="control-btn orange-btn">
        Set Speed
      </button>
    </div>
    <div class="direction-controls">
      {#if reel}
        <button 
          on:mousedown={() => handleWinchUpDown('up', 'PRESS')}
          on:mouseup={() => handleWinchUpDown('up', 'RELEASE')}
          on:mouseleave={() => handleWinchUpDown('up', 'RELEASE')}
          on:touchstart|preventDefault={() => handleWinchUpDown('up', 'PRESS')}
          on:touchend|preventDefault={() => handleWinchUpDown('up', 'RELEASE')}
          disabled={isLoading} 
          class="control-btn arrow-btn"
        >
          ▲
        </button>
        <button 
          on:mousedown={() => handleWinchUpDown('down', 'PRESS')}
          on:mouseup={() => handleWinchUpDown('down', 'RELEASE')}
          on:mouseleave={() => handleWinchUpDown('down', 'RELEASE')}
          on:touchstart|preventDefault={() => handleWinchUpDown('down', 'PRESS')}
          on:touchend|preventDefault={() => handleWinchUpDown('down', 'RELEASE')}
          disabled={isLoading} 
          class="control-btn arrow-btn"
        >
          ▼
        </button>
      {:else}
        <button 
          on:click={() => handleWinchUpDown('up', '')} 
          disabled={isLoading} 
          class="control-btn arrow-btn"
        >
          ▲
        </button>
        <button 
          on:click={() => handleWinchUpDown('down', '')} 
          disabled={isLoading} 
          class="control-btn arrow-btn"
        >
          ▼
        </button>
      {/if}
    </div>
    <div class="action-controls">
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
        on:click={() => sendCommand('CALIBRATION')} 
        disabled={isLoading} 
        class="control-btn"
      >
        Calibrate
      </button>
      <button 
      on:click={() => sendCommand('CMD_MODE_REEL')} 
      disabled={isLoading} 
      class="control-btn"
    >
      Reel
    </button>
    <button 
    on:click={() => sendCommand('CMD_MODE_HOME')} 
    disabled={isLoading} 
    class="control-btn"
  >
    Home
  </button>
    </div>
    <button 
      on:click={() => maintainanceOpen = !maintainanceOpen} 
      class="control-btn arrow-btn"
    >
      {maintainanceOpen ? '▲' : '▼'}
    </button>
  </div>

  <div class="stop-all">
    <button 
      on:click={stopAll}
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
      <button class="emergency-btn" on:click={emergencyReelout}>EMERGENCY REELOUT</button>
    </div>
  {/if}
</div>

<style>
  .winch-controls {
    display: flex;
    flex-direction: column;
    gap: 1rem;
    background-color: #2a2a2a;
    border-radius: 0.5rem;
    padding: 1rem;
  }
  .main-controls {
    display: grid;
    gap: 1rem;
  }
  .distance-controls, .speed-controls {
    display: grid;
    grid-template-columns: 1fr;
    gap: 0.5rem;
  }
  .direction-controls {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.5rem;
  }
  .action-controls {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
    gap: 0.5rem;
  }
  .meter-input {
    width: 100%;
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
    transition: background-color 0.2s;
  }
  .control-btn:hover {
    background-color: #333;
  }
  .orange-btn {
    background-color: #ff6b00;
    color: white;
  }
  .orange-btn:hover {
    background-color: #ff8c00;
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
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
    gap: 0.5rem;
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
