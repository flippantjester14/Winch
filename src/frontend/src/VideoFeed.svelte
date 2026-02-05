<script>
    import { onMount } from 'svelte';
  
    export let videoUrl;
    // let videoUrl = "http://10.42.0.1:8082/stream?dual_final_frames=1&extra_headers=1&advance_headers=1";
    let zoomLevel = 1;
    let isDragging = false;
    let startX, startY, translateX = 0, translateY = 0;
  
    function handleWheel(event) {
      event.preventDefault();
      const delta = event.deltaY > 0 ? -0.1 : 0.1;
      zoomLevel = Math.max(1, Math.min(3, zoomLevel + delta));
      updateTransform();
    }
  
    function handleMouseDown(event) {
      isDragging = true;
      startX = event.clientX - translateX;
      startY = event.clientY - translateY;
    }
  
    function handleMouseMove(event) {
      if (!isDragging) return;
      translateX = event.clientX - startX;
      translateY = event.clientY - startY;
      updateTransform();
    }
  
    function handleMouseUp() {
      isDragging = false;
    }
  
    function updateTransform() {
      const img = document.querySelector('.video-feed img');
      if (img) {
        img.style.transform = `scale(${zoomLevel}) translate(${translateX / zoomLevel}px, ${translateY / zoomLevel}px)`;
      }
    }
  
    onMount(() => {
      const container = document.querySelector('.video-feed');
      container.addEventListener('wheel', handleWheel, { passive: false });
    });
  </script>
  
  <div class="video-feed"
       on:mousedown={handleMouseDown}
       on:mousemove={handleMouseMove}
       on:mouseup={handleMouseUp}
       on:mouseleave={handleMouseUp}>
    <img src={videoUrl} alt="Live Camera Feed" />
    <div class="zoom-info">Zoom: {zoomLevel.toFixed(1)}x</div>
  </div>
  
  <style>
    .video-feed {
      width: 100%;
      height: 100%;
      overflow: hidden;
      position: relative;
      cursor: move;
    }
  
    .video-feed img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      transition: transform 0.1s ease-out;
    }
  
    .zoom-info {
      position: absolute;
      bottom: 10px;
      right: 10px;
      background-color: rgba(0, 0, 0, 0.5);
      color: white;
      padding: 5px 10px;
      border-radius: 5px;
      font-size: 14px;
    }
  </style>
  
  