<script>
  import CommandButtons from './CommandButtons.svelte';
  import WinchStatus from './WinchStatus.svelte';
  import VideoStream from './VideoStream.svelte';
</script>

<main class="container">
  <div class="card">
    <h1 class="title">RedWing Winch Controller</h1>
    <CommandButtons />
    <WinchStatus />
    <VideoStream />
  </div>
</main>

<style>
  :global(body) {
    background-color: #1a1a1a;
    font-family: Arial, sans-serif;
    color: #ffffff;
    margin: 0;
    padding: 0;
  }
  .container {
    max-width: 100%;
    padding: 1rem;
  }
  .card {
    background-color: #242424;
    border-radius: 0.5rem;
    padding: 1.5rem;
  }
  .title {
    color: #ffffff;
    text-align: center;
    margin-bottom: 2rem;
    font-size: 1.5rem;
  }
</style>
