"use strict";

// A small depth buffer keeps overlapping petals in the right order, even
// without WebGL. The gallery needs no notebook server or external scripts.
(() => {
  const canvas = byId("flower");
  const context = canvas.getContext("2d");
  if (!context) return;
  const { width, height } = canvas;
  const frame = context.createImageData(width, height);
  const depth = new Float32Array(width * height);
  const bloom = byId("bloom");
  const palette = byId("palette");
  const colors = {
    Crimson: ["#460822", "#9f1239", "#df1648", "#fc4565", "#ffad9e"],
    Blush: ["#61164b", "#b43c77", "#eb79a0", "#f9afbf", "#fff1df"],
    Gold: ["#7a2909", "#c45e0d", "#ed9415", "#ffc64a", "#fff0ac"]
  };
  const { PI, sin, cos } = Math;
  const defaults = { yaw: -PI / 4, tilt: .86, zoom: 1 };
  let view = { ...defaults };

  // Match the NumPy surface in Matplot2D3D/Rose in 3D.ipynb.
  function surface(opening) {
    const rows = [];
    for (let i = 0; i <= 720; i++) {
      const theta = -2 + (20 * PI + 2) * i / 720;
      const phase = 1 - ((3.6 * theta % (2 * PI) + 2 * PI) % (2 * PI)) / PI;
      const rim = 1 - .5 * (1.25 * phase ** 2 - .25) ** 2;
      const angle = opening * PI / 2 * Math.exp(-theta / (8 * PI));
      const row = [];
      for (let j = 0; j <= 28; j++) {
        const r = j / 28;
        const curl = 1.995653 * r ** 2 * (1.27689 * r - 1) ** 2 * sin(angle);
        const radius = rim * (r * sin(angle) + curl * cos(angle));
        const z = rim * (r * cos(angle) - curl * sin(angle));
        const shade = r * (.55 + .25 * rim + .2 * sin(angle));
        row.push({ x: radius * sin(theta), y: radius * cos(theta), z, shade });
      }
      rows.push(row);
    }
    return rows;
  }

  // Interpolate color and distance inside a projected triangle.
  function triangle(a, b, c, ramp) {
    const bx = b.u - a.u, by = b.v - a.v;
    const cx = c.u - a.u, cy = c.v - a.v;
    const area = bx * cy - by * cx;
    if (Math.abs(area) < .00001) return;
    const left = Math.max(0, Math.ceil(Math.min(a.u, b.u, c.u)));
    const right = Math.min(width - 1, Math.floor(Math.max(a.u, b.u, c.u)));
    const top = Math.max(0, Math.ceil(Math.min(a.v, b.v, c.v)));
    const bottom = Math.min(height - 1, Math.floor(Math.max(a.v, b.v, c.v)));
    const pixels = frame.data;
    for (let y = top; y <= bottom; y++) {
      for (let x = left; x <= right; x++) {
        const s = ((x - a.u) * cy - (y - a.v) * cx) / area;
        const t = ((y - a.v) * bx - (x - a.u) * by) / area;
        if (s < 0 || t < 0 || s + t > 1) continue;
        const index = y * width + x;
        const distance = (1 - s - t) * a.d + s * b.d + t * c.d;
        if (distance <= depth[index]) continue;
        depth[index] = distance;
        const light = (1 - s - t) * a.light + s * b.light + t * c.light;
        const stop = Math.min(3.999, Math.max(0, light * 4));
        const base = Math.floor(stop);
        for (let channel = 0; channel < 3; channel++) {
          const low = ramp[base][channel];
          pixels[index * 4 + channel] = low + (ramp[base + 1][channel] - low) * (stop - base);
        }
        pixels[index * 4 + 3] = 255;
      }
    }
  }

  let mesh = surface(bloom.valueAsNumber);
  function render() {
    const ramp = colors[palette.value].map(hex => hex.slice(1).match(/../g).map(v => parseInt(v, 16)));
    const { yaw, tilt, zoom } = view;
    const scale = height * .49 * zoom;
    let top = Infinity, bottom = -Infinity;
    for (const row of mesh) {
      for (const point of row) {
        const { x, y, z } = point;
        const near = y * cos(yaw) - x * sin(yaw);
        point.u = width / 2 + scale * (x * cos(yaw) + y * sin(yaw));
        point.v = scale * (near * sin(tilt) - z * cos(tilt));
        point.d = near * cos(tilt) + z * sin(tilt);
        top = Math.min(top, point.v);
        bottom = Math.max(bottom, point.v);
      }
    }

    depth.fill(-Infinity);
    frame.data.fill(0);
    for (const [i, row] of mesh.entries()) {
      const previous = mesh[i - 1];
      for (const [j, point] of row.entries()) {
        point.v += (height - top - bottom) / 2;
        // Highlight curled rims and shade the folds toward the center.
        const edge = (j / (row.length - 1)) ** 8;
        point.light = .62 * point.shade + .28 * edge + .12 * point.d - .06 * point.x;
        if (!i || !j) continue;
        triangle(previous[j - 1], row[j - 1], point, ramp);
        triangle(previous[j - 1], previous[j], point, ramp);
      }
    }
    context.putImageData(frame, 0, 0);
    byId("closer").disabled = zoom >= 2;
    byId("farther").disabled = zoom <= .6;
    byId("opening").value = bloom.valueAsNumber.toFixed(1) + "×";
    canvas.setAttribute("aria-label", palette.value + " 3D rose, bloom " + byId("opening").value);
  }

  let scheduled = false;
  function rotate(dx, dy) {
    view.yaw += dx;
    view.tilt = Math.max(-PI / 2, Math.min(PI / 2, view.tilt + dy));
    if (!scheduled) {
      scheduled = true;
      requestAnimationFrame(() => {
        scheduled = false;
        render();
      });
    }
  }

  let drag;
  canvas.addEventListener("pointerdown", event => {
    if (!event.isPrimary || event.button !== 0) return;
    canvas.setPointerCapture(event.pointerId);
    drag = event;
  });
  canvas.addEventListener("pointermove", event => {
    if (event.pointerId !== drag?.pointerId) return;
    const speed = PI / canvas.clientHeight;
    rotate((event.clientX - drag.clientX) * speed, (event.clientY - drag.clientY) * speed);
    drag = event;
  });
  canvas.addEventListener("lostpointercapture", () => { drag = null; });
  const keys = { ArrowLeft: [-.2, 0], ArrowRight: [.2, 0], ArrowUp: [0, .15], ArrowDown: [0, -.15] };
  canvas.addEventListener("keydown", event => {
    if (!Object.hasOwn(keys, event.key)) return;
    event.preventDefault();
    rotate(...keys[event.key]);
  });
  byId("closer").onclick = () => { view.zoom = Math.min(2, view.zoom + .2); render(); };
  byId("farther").onclick = () => { view.zoom = Math.max(.6, view.zoom - .2); render(); };
  byId("overhead").onclick = () => { view.tilt = PI / 2; render(); };
  palette.onchange = render;
  bloom.oninput = () => { mesh = surface(bloom.valueAsNumber); render(); };
  byId("reset").addEventListener("click", () => {
    if (byId("rose").hidden) return;
    view = { ...defaults };
    palette.selectedIndex = 0;
    bloom.value = bloom.defaultValue;
    mesh = surface(bloom.valueAsNumber);
    render();
  });

  function showRose(enabled) {
    byId("open-rose").setAttribute("aria-pressed", String(enabled));
    byId("open-curves").setAttribute("aria-pressed", String(!enabled));
    byId("rose").hidden = !enabled;
    byId("curve-view").hidden = enabled;
  }
  render();
  byId("open-rose").hidden = false;
  byId("open-rose").onclick = () => showRose(true);
  byId("open-curves").onclick = () => showRose(false);
  showRose(true);
  const thumbnail = byId("rose-thumbnail");
  thumbnail.getContext("2d").drawImage(canvas, 0, 0, thumbnail.width, thumbnail.height);
  thumbnail.hidden = false;
  thumbnail.previousElementSibling.hidden = true;
  for (const link of [thumbnail.parentElement, byId("try-rose")]) {
    link.href = "#playground";
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      showRose(true);
      requestAnimationFrame(() => canvas.focus({ preventScroll: true }));
    });
  }
  byId("try-rose").textContent = "Explore rose ↑";
})();
