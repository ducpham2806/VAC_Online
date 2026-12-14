// Browser presentation cadence. This does not measure GPU time or Godot physics ticks.
export function frameStats(intervals: readonly number[]) {
  if (!intervals.length) throw new Error('Missing frame intervals');
  const sorted = [...intervals].sort((a, b) => a - b);
  const elapsed = intervals.reduce((sum, dt) => sum + dt, 0);
  return {
    fps: Math.round(1000 * intervals.length / elapsed),
    p95: Math.round(sorted[Math.ceil(sorted.length * 0.95) - 1]),
    stalls: intervals.filter(dt => dt > 50).length,
  };
}

export function installFrameMeter() {
  const panel = document.createElement('div');
  panel.id = 'vac-frame-meter';
  panel.style.cssText = `
    position:fixed;z-index:10000;left:50%;transform:translateX(-50%);
    top:calc(env(safe-area-inset-top,0px) + 8px);display:flex;align-items:center;
    gap:8px;border-radius:16px;padding:3px;background:#123f34;color:white;
    font:600 14px system-ui;white-space:nowrap;box-shadow:0 2px 6px #0003`;
  const label = document.createElement('output');
  label.style.cssText = 'padding-left:9px';
  label.hidden = true;
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = 'Đo 10 giây';
  button.style.cssText = 'min-height:44px;border:0;border-radius:13px;padding:0 12px;background:#ffe9ad;color:#322210;font:inherit;touch-action:manipulation';
  panel.append(label, button);
  document.body.append(panel);

  let pending: number | undefined;
  function stop(message: string) {
    if (pending !== undefined) cancelAnimationFrame(pending);
    pending = undefined;
    label.hidden = false;
    label.textContent = message;
    button.textContent = 'Đo lại';
  }
  function interrupt() {
    if (pending !== undefined) stop('Đã ngắt');
  }
  document.addEventListener('visibilitychange', interrupt);
  window.addEventListener('pagehide', interrupt);
  window.addEventListener('resize', interrupt);
  button.onclick = () => {
    if (pending !== undefined) return interrupt();
    const intervals: number[] = [];
    let start: number | undefined;
    let last = 0;
    label.hidden = false;
    label.textContent = 'Đang đo · 10 s';
    button.textContent = 'Dừng';
    function sample(now: number) {
      if (start === undefined) start = now;
      else if (now > last) intervals.push(now - last);
      last = now;
      const elapsed = now - start;
      if (elapsed >= 10000) {
        const { fps, p95, stalls } = frameStats(intervals);
        stop(`${fps} FPS · P95 ${p95} ms · >50 ms ×${stalls}`);
        return;
      }
      const countdown = Math.ceil((10000 - elapsed) / 1000);
      if (label.textContent !== `Đang đo · ${countdown} s`) label.textContent = `Đang đo · ${countdown} s`;
      pending = requestAnimationFrame(sample);
    }
    pending = requestAnimationFrame(sample);
  };
}
