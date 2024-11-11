<script>
  import CommandButtons from './CommandButtons.svelte';
  import WinchStatus from './WinchStatus.svelte';
</script>

<main class="container mx-auto p-4">
  <div class="card w-full max-w-2xl mx-auto bg-white shadow-lg rounded-lg overflow-hidden">
    <div class="p-6">
      <h1 class="text-2xl font-bold mb-2">RedWing Winch Control System</h1>
      <p class="text-gray-600 mb-4">Control and monitor your winch operations</p>
      <CommandButtons />
      <WinchStatus />
    </div>
  </div>
</main>

<style>
  :global(body) {
    background-color: #f0f0f0;
    font-family: Arial, sans-serif;
  }
  .container {
    max-width: 100%;
    padding: 1rem;
  }
  .card {
    background-color: white;
    border-radius: 0.5rem;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  }
</style>
