// Layered castle scene: depth parallax from pointer, device tilt and scroll, with a gentle idle drift.
const scene = document.getElementById("scene");
if (scene) {
  const q = (s) => scene.querySelector(s);
  const L = [
    { el: q(".ly--sky"), k: 0.2 },
    { el: q(".cdls--far"), k: 0.42 },
    { el: q(".ly--castle"), k: 0.6 },
    { el: q(".ly--front"), k: 1 },
    { el: q(".cdls--near"), k: 1.45 },
  ].filter((l) => l.el);
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const clamp = (v, a = -1, b = 1) => Math.max(a, Math.min(b, v));
  let tx = 0, ty = 0, cx = 0, cy = 0, sp = 0, csp = 0, lastInput = -1e9, gyro = false, g0 = null, b0 = null, visible = true, raf = 0;

  const onMove = (e) => {
    if (gyro) return;
    tx = clamp((e.clientX / innerWidth - 0.5) * 2);
    ty = clamp((e.clientY / innerHeight - 0.5) * 2);
    lastInput = performance.now();
  };
  const onTilt = (e) => {
    if (e.gamma == null || e.beta == null) return;
    let g = e.gamma, b = e.beta;
    const ang = (screen.orientation && screen.orientation.angle) || 0;
    if (ang === 90) [g, b] = [b, -g]; else if (ang === 270 || ang === -90) [g, b] = [-b, g];
    if (g0 === null) { g0 = g; b0 = b; }
    g0 += (g - g0) * 0.008; b0 += (b - b0) * 0.008; // slowly re-centre on the way the phone is held
    tx = clamp((g - g0) / 16); ty = clamp((b - b0) / 16);
    gyro = true; lastInput = performance.now();
  };
  let drag = null;
  const onDown = (e) => { if (e.pointerType === "mouse") return; drag = { x: e.clientX, y: e.clientY, tx, ty }; };
  const onDrag = (e) => {
    if (!drag || gyro) return;
    const w = scene.offsetWidth || 1;
    tx = clamp(drag.tx + ((e.clientX - drag.x) / w) * 2.6);
    ty = clamp(drag.ty + ((e.clientY - drag.y) / w) * 1.4);
    lastInput = performance.now() + 1800; // hold the pose a moment after letting go
  };
  const onUp = () => { drag = null; };
  const onScroll = () => { sp = clamp(scrollY / Math.max(1, scene.offsetHeight), 0, 1); };

  function frame(t) {
    raf = 0;
    if (!visible) return;
    if (t - lastInput > 2600) { // idle: drift like air moving
      tx = Math.sin(t / 3900) * 0.55 + Math.sin(t / 1700) * 0.08; ty = Math.sin(t / 5100) * 0.34;
    }
    cx += (tx - cx) * 0.06; cy += (ty - cy) * 0.06; csp += (sp - csp) * 0.18;
    const w = scene.offsetWidth, h = scene.offsetHeight;
    const amp = Math.min(30, Math.max(16, w * 0.022));
    for (const l of L) {
      const x = -cx * amp * l.k;
      const y = -cy * amp * 0.7 * l.k + csp * h * 0.32 * (1.15 - Math.min(l.k, 1.15));
      const s = 1 + csp * 0.07 * l.k;
      l.el.style.transform = `translate3d(${x.toFixed(2)}px, ${y.toFixed(2)}px, 0) scale(${s.toFixed(4)})`;
    }
    raf = requestAnimationFrame(frame);
  }
  const start = () => { if (!raf && visible && !still.matches) raf = requestAnimationFrame(frame); };

  function hint() {
    const h = document.getElementById("dragHint");
    if (!h) return;
    h.hidden = false;
    setTimeout(() => h.classList.add("out"), 3200);
    setTimeout(() => { h.hidden = true; }, 4200);
  }
  function wireMotion() {
    if (still.matches) return;
    addEventListener("pointermove", (e) => { if (e.pointerType === "mouse") onMove(e); }, { passive: true });
    addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    const D = window.DeviceOrientationEvent;
    const coarse = matchMedia("(pointer: coarse)").matches;
    if (D && coarse) {
      if (typeof D.requestPermission === "function") {
        const btn = document.getElementById("motionBtn");
        if (btn) {
          btn.hidden = false;
          btn.addEventListener("click", async () => {
            let ok = false;
            try { ok = (await D.requestPermission()) === "granted"; } catch (e) { ok = false; }
            if (ok) addEventListener("deviceorientation", onTilt);
            btn.hidden = true;
            
          });
        }
      } else {
        addEventListener("deviceorientation", onTilt);
      }

    }
    new IntersectionObserver((es) => { visible = es[0].isIntersecting; if (visible) start(); }, { threshold: 0 }).observe(scene);
    document.addEventListener("visibilitychange", () => { visible = !document.hidden; if (visible) start(); });
    start();
  }
  wireMotion();
  still.addEventListener?.("change", () => { if (still.matches) L.forEach((l) => (l.el.style.transform = "")); else wireMotion(); });
}
