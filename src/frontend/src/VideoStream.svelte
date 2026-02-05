<script>
    let videoUrl = "http://10.42.0.1:8082/stream?dual_final_frames=1&extra_headers=1&advance_headers=1";
</script>

<div class="video-container">
    <h2>Live Camera Feed</h2>
    <img src={videoUrl} alt="Live Camera Feed" />
</div>

<style>
    .video-container {
        margin-top: 20px;
        padding: 10px;
        border: 2px solid #ff8800;
        border-radius: 10px;
        background-color: rgba(0, 0, 0, 0.8);
        text-align: center;
        width: 100%;
        height: 100%;
    }
    h2 {
        color: #ff8800;
        margin-bottom: 10px;
    }
    img {
        width: 100%;
        height: calc(100% - 40px);
        object-fit: cover;
        border-radius: 8px;
    }
</style>