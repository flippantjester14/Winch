<script>
  import api from './api.js';

  async function sendCommand(command) {
    try {
      const response = await api.post('/winch/command', { command });
      alert(response.data.status);
    } catch (error) {
      alert('Error sending command');
    }
  }
</script>

<div class="command-buttons">
  <button on:click={() => sendCommand('winch_down')}>Winch Down</button>
  <button on:click={() => sendCommand('winch_up')}>Winch Up</button>
  <button on:click={() => sendCommand('standby')}>Standby</button>
  <button on:click={() => sendCommand('delivery')}>Delivery</button>
  <button on:click={() => sendCommand('pickup')}>Pickup</button>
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
