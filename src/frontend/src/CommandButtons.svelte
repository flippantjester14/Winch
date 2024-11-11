<script>
  import api from './api.js';

  let activeTab = 'standby';
  let distance = '';
  let isLoading = false;

  async function sendCommand(command) {
    isLoading = true;
    try {
      const response = await api.post('/winch/command', { command });
      console.log('Response:', response.data);
      alert(response.data.status);
    } catch (error) {
      console.error('Error details:', error);
      alert('Error sending command');
    } finally {
      isLoading = false;
    }
  }

  function handleDeliveryCommand(action) {
    if (action === 'down') {
      sendCommand('CMD_ACTION_DELIVERY_WINCH_DOWN');
    } else if (action === 'up') {
      sendCommand('CMD_ACTION_DELIVERY_WINCH_UP');
    }
  }
</script>

<div class="command-buttons">
  <div class="tabs">
    <button class:active={activeTab === 'standby'} on:click={() => activeTab = 'standby'}>Standby</button>
    <button class:active={activeTab === 'delivery'} on:click={() => activeTab = 'delivery'}>Delivery</button>
    <button class:active={activeTab === 'pickup'} on:click={() => activeTab = 'pickup'}>Pickup</button>
  </div>

  <div class="tab-content">
    {#if activeTab === 'standby'}
      <button on:click={() => sendCommand('CMD_MODE_STANDBY')} disabled={isLoading}>
        {isLoading ? 'Loading...' : 'Enter Standby Mode'}
      </button>
    {:else if activeTab === 'delivery'}
      <button on:click={() => sendCommand('CMD_MODE_DELIVERY')} disabled={isLoading}>
        {isLoading ? 'Loading...' : 'Enter Delivery Mode'}
      </button>
      <div class="delivery-controls">
        <input type="number" bind:value={distance} placeholder="Distance (m)" />
        <button on:click={() => handleDeliveryCommand('down')} disabled={isLoading}>
          Winch Down
        </button>
        <button on:click={() => handleDeliveryCommand('up')} disabled={isLoading}>
          Winch Up
        </button>
      </div>
    {:else if activeTab === 'pickup'}
      <button on:click={() => sendCommand('CMD_MODE_PICKUP')} disabled={isLoading}>
        {isLoading ? 'Loading...' : 'Enter Pickup Mode'}
      </button>
    {/if}
  </div>
</div>

<style>
  .command-buttons {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }
  .tabs {
    display: flex;
    gap: 0.5rem;
  }
  .tabs button {
    flex: 1;
    padding: 0.5rem;
    border: none;
    background-color: #e0e0e0;
    cursor: pointer;
  }
  .tabs button.active {
    background-color: #007bff;
    color: white;
  }
  .tab-content {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }
  button {
    padding: 0.5rem 1rem;
    font-size: 1em;
    cursor: pointer;
    background-color: #007bff;
    color: white;
    border: none;
    border-radius: 0.25rem;
  }
  button:disabled {
    background-color: #cccccc;
    cursor: not-allowed;
  }
  .delivery-controls {
    display: flex;
    gap: 0.5rem;
  }
  input {
    padding: 0.5rem;
    font-size: 1em;
    border: 1px solid #ccc;
    border-radius: 0.25rem;
  }
</style>