<script lang="ts">
  import { onMount } from 'svelte';
  import { slide } from 'svelte/transition';
  import api from './api.js';
  import ConfirmDialog from './ConfirmDialog.svelte';

  export let status;

  let distance = 0;
  let speed = 1;
  let isLoading = false;
  let maintainanceOpen = false;
  let delivery = false;
  let pickup = false;
  let reelout = false;
  let reel = false;
  let reelWinchUpPressed = false;
  let reelWinchDownPressed = false;
  let isButtonPressed = { up: false, down: false };
  let isDialogOpen = false;

  $: {
    if (status.state === 'MODE_DELIVERY') {
      delivery = true;
      pickup = false;
      reel = false;
    } else if (status.state === 'MODE_PICKUP') {
      pickup = true;
      delivery = false;
      reel = false;
    } else if (status.state === 'MODE_REEL') {
      pickup = false;
      delivery = false;
      reel = true;
    } else if (status.state === 'ACTION_REEL_IN') {
      pickup = false;
      delivery = false;
      reel = true;
    } 
    else if (status.state === 'ACTION_REEL_OUT') {
      pickup = false;
      delivery = false;
      reel = true;
      
    }else {
      delivery = false;
      pickup = false;
      reel = false;
    }
  }

  function handleWinchUpDown1(direction, action) {
    if (delivery) {
      sendCommand(`CMD_ACTION_DELIVERY_WINCH_${direction.toUpperCase()}`);
    } else if (pickup) {
      sendCommand(`CMD_ACTION_PICKUP_WINCH_${direction.toUpperCase()}`);
    } else if (reel) {
      sendCommand(`CMD_ACTION_REEL_WINCH_${direction.toUpperCase()}_${action}`);
    }
  }

  function handleWinchUpDown(direction, action) {
    if (delivery) {
      sendCommand(`CMD_ACTION_DELIVERY_WINCH_${direction.toUpperCase()}`);
    } else if (pickup) {
      sendCommand(`CMD_ACTION_PICKUP_WINCH_${direction.toUpperCase()}`);
    } else if (reel || reelWinchUpPressed || reelWinchDownPressed) {
      if (action === 'PRESS') {
        sendCommand(`CMD_ACTION_REEL_WINCH_${direction.toUpperCase()}_PRESS`);
        if (direction === 'up') {
          reelWinchUpPressed = true;
          reel = true;
        } else {
          reelWinchDownPressed = true;
          reel = true;
        }
      } else if (action === 'RELEASE') {
        sendCommand(`CMD_ACTION_REEL_WINCH_${direction.toUpperCase()}_RELEASE`);
        if (direction === 'up') {
          reelWinchUpPressed = false;
          reel = false;
        } else {
          reelWinchDownPressed = false;
          reel = false;
        }
      }
    }
  }

  async function sendCommand(command) {
    isLoading = true;
    if (command == 'CMD_MODE_DELIVERY') {
      delivery = true;
      pickup = false;
      reelout = false;
      reel = false;
    }
    if (command == 'CMD_MODE_PICKUP') {
      delivery = false;
      pickup = true;
      reelout = false;
      reel = false;
    }
    if (command == 'Emergency_Reelout') {
      delivery = false;
      pickup = false;
      reelout = true;
      reel = false;
    }
    if (command == 'CMD_MODE_REEL') {
      delivery = false;
      pickup = false;
      reelout = false;
      reel = true;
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

  async function stopAll(){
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

  function openEmergencyReeloutDialog() {
    isDialogOpen = true;
  }

  async function confirmEmergencyReelout() {
    isDialogOpen = false;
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

  function cancelEmergencyReelout() {
    isDialogOpen = false;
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

  function releaseReelButtons() {
    ['up', 'down'].forEach(direction => {
      if (isButtonPressed[direction]) {
        handleWinchUpDown(direction, 'RELEASE');
      }
    });
  }

  onMount(() => {
    return () => {
      releaseReelButtons();
    };
  });

  $: {
    if (!reel) {
      releaseReelButtons();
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
    {#if reel || reelWinchUpPressed || reelWinchDownPressed}
    <div class="reel-controls">
      <button 
        on:click={() => sendCommand('CMD_ACTION_REEL_WINCH_UP_PRESS')}
        disabled={isLoading} 
        class="control-btn arrow-btn"
      >
        Reel Up
      </button>
      <button 
        on:click={() => sendCommand('CMD_ACTION_REEL_WINCH_DOWN_PRESS')}
        disabled={isLoading} 
        class="control-btn arrow-btn"
      >
        Reel Down
      </button>
      <button 
        on:click={() => sendCommand('CMD_ACTION_REEL_WINCH_UP_RELEASE')}
        disabled={isLoading} 
        class="control-btn arrow-btn"
      >
        Release Up
      </button>
      <button 
        on:click={() => sendCommand('CMD_ACTION_REEL_WINCH_DOWN_RELEASE')}
        disabled={isLoading} 
        class="control-btn arrow-btn"
      >
        Release Down
      </button>
    </div>
    {:else}
      <div class="direction-controls">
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
      </div>
    {/if}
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
      <!-- <button 
        on:click={() => sendCommand('ACTIVATE')} 
        disabled={isLoading} 
        class="control-btn"
      >
        Activate
      </button> -->
      <!-- <button 
        on:click={() => sendCommand('CALIBRATION')} 
        disabled={isLoading} 
        class="control-btn"
      >
        Calibrate
      </button> -->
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
      <button class="emergency-btn" on:click={openEmergencyReeloutDialog}>EMERGENCY REELOUT</button>
    </div>
  {/if}
</div>

<ConfirmDialog
  isOpen={isDialogOpen}
  onConfirm={confirmEmergencyReelout}
  onCancel={cancelEmergencyReelout}
  message="Are you sure you want to execute emergency reelout?"
/>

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
  .direction-controls, .reel-controls {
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
  }.orange-btn:hover {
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
  .pressed {
    background-color: #ff6b00;
    color: white;
  }
</style>

