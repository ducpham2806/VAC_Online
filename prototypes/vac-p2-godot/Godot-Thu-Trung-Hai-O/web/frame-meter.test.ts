import { expect, it, vi } from 'vitest';
import { frameStats, installFrameMeter } from './frame-meter';

it('uses elapsed time, nearest-rank p95 and strictly over 50 ms', () => {
  expect(frameStats([100, ...Array<number>(18).fill(20), 50])).toEqual({ fps: 39, p95: 50, stalls: 1 });
});

it('discards interrupted windows and stops sampling after ten seconds', () => {
  const frames = new Map<number, FrameRequestCallback>();
  let id = 0;
  vi.stubGlobal('requestAnimationFrame', (fn: FrameRequestCallback) => {
    frames.set(++id, fn);
    return id;
  });
  vi.stubGlobal('cancelAnimationFrame', (key: number) => frames.delete(key));
  const tick = (now: number) => {
    const callback = frames.get(id);
    frames.delete(id);
    callback?.(now);
  };
  try {
    installFrameMeter();
    const panel = document.querySelector('#vac-frame-meter')!;
    const button = panel.querySelector('button')!;
    for (const event of ['resize', 'visibilitychange', 'pagehide']) {
      button.click();
      tick(0);
      tick(500);
      (event === 'visibilitychange' ? document : window).dispatchEvent(new Event(event));
      expect(frames.size).toBe(0);
      expect(panel.textContent).toContain('Đã ngắt');
    }
    button.click();
    for (let i = 0; i <= 500; i++) tick(i * 20);
    expect(panel.textContent).toContain('50 FPS · P95 20 ms · >50 ms ×0');
    expect(frames.size).toBe(0);
    panel.remove();
  } finally {
    vi.unstubAllGlobals();
  }
});
