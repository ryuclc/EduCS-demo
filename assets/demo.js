/* Progressive enhancement only: the recordings work with JavaScript disabled. */
(() => {
  const players = [...document.querySelectorAll('.corpus-card audio')];
  const speed = document.getElementById('playback-rate');
  const speedTools = document.querySelector('.playback-tools');

  if (speed && speedTools && players.length) {
    speedTools.hidden = false;
    speed.addEventListener('change', () => {
      const rate = Number(speed.value);
      if (![0.5, 0.75, 1, 1.25].includes(rate)) return;
      players.forEach((player) => { player.playbackRate = rate; });
    });
  }

  let playing;
  document.addEventListener('play', (event) => {
    if (!(event.target instanceof HTMLAudioElement)) return;
    if (playing && playing !== event.target) playing.pause();
    playing = event.target;
  }, true);

  players.forEach((player) => {
    const error = player.closest('.corpus-card').querySelector('.audio-error');
    const showError = () => { if (error) error.hidden = false; };
    player.addEventListener('error', showError);
    if (player.error) showError();
  });
})();
