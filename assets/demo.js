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

  players.forEach((player) => {
    // Never autoplay; only pause other samples after the user starts one.
    player.addEventListener('play', () => {
      players.forEach((other) => {
        if (other !== player) other.pause();
      });
    });
    const error = player.closest('.corpus-card').querySelector('.audio-error');
    const showError = () => { if (error) error.hidden = false; };
    player.addEventListener('error', showError);
    if (player.error) showError();
  });
})();
