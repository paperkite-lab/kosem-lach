// Layered castle scene. Phone: depth parallax from tilt with a gentle idle drift. Computer: still picture, candles bob; both ease away on scroll.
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

  // computer (no touch): the picture holds still; only the candles bob (CSS) and the scene eases away on scroll
  const desk = !(matchMedia("(pointer: coarse)").matches || navigator.maxTouchPoints > 0);
  function frame(t) {
    raf = 0;
    if (!visible) return;
    if (desk) { tx = 0; ty = 0; }
    else if (t - lastInput > 2600) { // idle: drift like air moving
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
  let force = false; // the reader turned motion on by hand (overrides the reduced-motion setting)
  const allowed = () => force || !still.matches;
  const start = () => { if (!raf && visible && allowed()) raf = requestAnimationFrame(frame); };
  let wired = false;
  function wireMotion() {
    if (wired) return; wired = true;
    addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    const D = window.DeviceOrientationEvent;
    const touch = matchMedia("(pointer: coarse)").matches || navigator.maxTouchPoints > 0;
    const btn = document.getElementById("motionBtn");
    const needsAsk = D && typeof D.requestPermission === "function";
    if (D && touch && !needsAsk && !still.matches) addEventListener("deviceorientation", onTilt);
    if (btn && D && touch && (needsAsk || still.matches)) {
      let remembered = false;
      try { remembered = localStorage.getItem("hp-motion") === "on"; } catch (e) {}
      btn.hidden = remembered;
      let busy = false, on = false;
      const enable = async (quiet) => {
        if (busy || on) return; busy = true;
        let ok = true;
        if (needsAsk) { try { ok = (await D.requestPermission()) === "granted"; } catch (e) { ok = false; } }
        if (ok) {
          on = true;
          addEventListener("deviceorientation", onTilt);
          force = true; start();
          btn.hidden = true;
          try { localStorage.setItem("hp-motion", "on"); } catch (e) {}
          detach();
        } else if (quiet === true) {
          // the browser forgot the earlier approval: show the button again
          try { localStorage.removeItem("hp-motion"); } catch (e) {}
          btn.hidden = false;
        } else {
          btn.textContent = "הדפדפן לא אישר גישה לתנועת הטלפון";
          setTimeout(() => { btn.hidden = true; }, 3500);
        }
        busy = false;
      };
      const sceneTap = (e) => { if (!e.target.closest("a, button")) enable(); };
      // the reader already approved once: renew it silently on the first touch anywhere
      // (iOS needs a tap to ask, but answers at once, without a prompt, once allowed)
      const anyTouch = () => enable(true);
      const detach = () => {
        scene.removeEventListener("click", sceneTap);
        removeEventListener("touchend", anyTouch, true);
        removeEventListener("click", anyTouch, true);
      };
      btn.addEventListener("click", () => enable());
      scene.addEventListener("click", sceneTap);
      if (remembered) {
        addEventListener("touchend", anyTouch, { capture: true, passive: true });
        addEventListener("click", anyTouch, true);
      }
    }
    new IntersectionObserver((es) => { visible = es[0].isIntersecting; if (visible) start(); }, { threshold: 0 }).observe(scene);
    document.addEventListener("visibilitychange", () => { visible = !document.hidden; if (visible) start(); });
    start();
  }
  wireMotion();
  still.addEventListener?.("change", () => { if (still.matches && !force) L.forEach((l) => (l.el.style.transform = "")); else start(); });
}
