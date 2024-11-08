<script>
  import api from './api.js';

  async function sendCommand(command) {
    try {
      const response = await api.post('/winch/command', { command });
      console.log('Response:', response.data);
      alert(response.data.status);
    } catch (error) {
      console.error('Error details:', error);
      alert('Error sending command');
    }
  }
</script>

<div class="command-buttons">
  <button on:click={() => sendCommand('CMD_ACTION_DELIVERY_WINCH_DOWN')}>Winch Down</button>
  <button on:click={() => sendCommand('CMD_ACTION_DELIVERY_WINCH_UP')}>Winch Up</button>
  <button on:click={() => sendCommand('CMD_MODE_STANDBY')}>Standby</button>
  <button on:click={() => sendCommand('CMD_MODE_DELIVERY')}>Delivery</button>
  <button on:click={() => sendCommand('CMD_MODE_PICKUP')}>Pickup</button>
</div>


<style>
  .command-buttons {
    display: flex;
    gap: 10px;
    margin: 20px;
  }
  button {
    padding: 10px;
    font-size: 1em;
    cursor: pointer;
  }
</style>
