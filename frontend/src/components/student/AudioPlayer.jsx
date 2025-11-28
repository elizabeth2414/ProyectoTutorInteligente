const AudioPlayer = () => {
    return (
      <div>
        <audio controls>
          <source src="/audio/sample.mp3" type="audio/mpeg" />
          Tu navegador no soporta el elemento de audio.
        </audio>
      </div>
    );
  };
  
  export default AudioPlayer;
  