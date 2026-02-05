<script>
    export let isOpen;
    export let onConfirm;
    export let onCancel;
    export let message;
  </script>
  
  {#if isOpen}
    <div class="dialog-overlay">
      <div class="dialog-content">
        <p>{message}</p>
        <div class="dialog-actions">
          <button on:click={onConfirm} class="confirm-btn">Yes</button>
          <button on:click={onCancel} class="cancel-btn">No</button>
        </div>
      </div>
    </div>
  {/if}
  
  <style>
    .dialog-overlay {
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background-color: rgba(0, 0, 0, 0.5);
      display: flex;
      justify-content: center;
      align-items: center;
      z-index: 1000;
    }
  
    .dialog-content {
      background-color: #2a2a2a;
      padding: 2rem;
      border-radius: 0.5rem;
      box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
      max-width: 400px;
      width: 90%;
    }
  
    p {
      color: white;
      margin-bottom: 1.5rem;
      text-align: center;
    }
  
    .dialog-actions {
      display: flex;
      justify-content: center;
      gap: 1rem;
    }
  
    button {
      padding: 0.5rem 1rem;
      font-size: 1em;
      cursor: pointer;
      border: 2px solid #ff6b00;
      border-radius: 0.25rem;
      transition: background-color 0.2s;
    }
  
    .confirm-btn {
      background-color: #ff6b00;
      color: white;
    }
  
    .confirm-btn:hover {
      background-color: #ff8c00;
    }
  
    .cancel-btn {
      background-color: #242424;
      color: white;
    }
  
    .cancel-btn:hover {
      background-color: #333;
    }
  </style>
  
  