<script>
  import CommandButtons from './CommandButtons.svelte';
  import WinchStatus from './WinchStatus.svelte';
</script>

<main>
  <h1>RedWing Winch Control System</h1>
  <CommandButtons />
  <WinchStatus />
</main>

<style>
  main {
    text-align: center;
    margin: 20px;
  }
</style>
