<script>
  export let status;
</script>

<div class="winch-status">
  <div class="status-header">
    <div class="active-indicator" class:active={status.isActive}></div>
    <div class="status-title">System {status.isActive ? 'Active' : 'Inactive'}</div>
  </div>
  <div class="status-grid">
    <div class="status-item">
      <strong>State:</strong> {status.state}
    </div>
    <div class="status-item">
      <strong>System Version:</strong> {status.version}
    </div>
    <div class="status-item">
      <strong>Rangefinder:</strong> {status.rangefinder} cm
    </div>
    <div class="status-item">
      <strong>Home:</strong> {status.home}
    </div>
    <div class="status-item">
      <strong>Motor Rotation:</strong> {status.motor_rotation}
    </div>
    <div class="status-item">
      <strong>Winch Position:</strong> {status.winch_pos} cm
    </div>
    <div class="status-item">
      <strong>Motor Lock:</strong> {status.motor_lock}
    </div>
    <div class="status-item">
      <strong>Delivery Distance:</strong> {status.delivery_distance}
    </div>
    <div class="status-item">
      <strong>Pickup Distance:</strong> {status.pickup_distance}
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
    margin-bottom: 1rem;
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
  .status-title {
    font-weight: bold;
    color: #ff6b00;
  }
  .status-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 0.5rem;
  }
  .status-item {
    padding: 0.5rem;
    background-color: #2a2a2a;
    border-radius: 0.25rem;
  }
  strong {
    color: #ff6b00;
  }
</style>