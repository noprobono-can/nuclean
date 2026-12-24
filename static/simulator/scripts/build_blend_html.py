# Kampüs sahnesini tek başına açılan pazarlama HTML dosyasına gömer.
import base64
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLB = os.path.join(ROOT, "assets", "twin", "smr_twin_scene.glb")
META = os.path.join(ROOT, "assets", "twin", "smr_twin_scene.json")
THREE = os.path.join(ROOT, "three.min.js")
LOADER = os.path.join(ROOT, "glb-loader.js")
OUT = os.path.join(ROOT, "smr-blend.html")

VIEWER = r"""
(function () {
  var canvas = document.getElementById("view");
  var zonesEl = document.getElementById("zones");
  var meta = JSON.parse(document.getElementById("scene-meta").textContent);
  var raw = document.getElementById("scene-glb").textContent.trim();
  var bin = Uint8Array.from(atob(raw), function (c) { return c.charCodeAt(0); });
  var renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true, alpha: false });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  var scene = new THREE.Scene();
  scene.fog = new THREE.Fog("#d5e0e4", 520, 1700);
  var camera = new THREE.PerspectiveCamera(32, 1, 0.6, 12000);

  var skyCanvas = document.createElement("canvas");
  skyCanvas.width = 16;
  skyCanvas.height = 512;
  var skyCtx = skyCanvas.getContext("2d");
  var skyGrad = skyCtx.createLinearGradient(0, 0, 0, 512);
  skyGrad.addColorStop(0, "#2f6f9e");
  skyGrad.addColorStop(0.42, "#7eafc8");
  skyGrad.addColorStop(0.72, "#c5d5dc");
  skyGrad.addColorStop(1, "#e2d2b4");
  skyCtx.fillStyle = skyGrad;
  skyCtx.fillRect(0, 0, 16, 512);
  var skyTex = new THREE.CanvasTexture(skyCanvas);
  skyTex.colorSpace = THREE.SRGBColorSpace;
  skyTex.wrapS = THREE.RepeatWrapping;
  var sky = new THREE.Mesh(
    new THREE.SphereGeometry(1600, 40, 24),
    new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide, fog: false, depthWrite: false, depthTest: false })
  );
  sky.frustumCulled = false;
  sky.renderOrder = -1000;
  scene.add(sky);
  scene.background = new THREE.Color("#7eafc8");
  renderer.setClearColor("#7eafc8", 1);

  scene.add(new THREE.HemisphereLight("#d7e7f2", "#6a6248", 0.62));
  var sun = new THREE.DirectionalLight("#ffe2b8", 2.35);
  sun.position.set(120, 160, 70);
  sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096);
  sun.shadow.camera.near = 20;
  sun.shadow.camera.far = 480;
  sun.shadow.camera.left = -180;
  sun.shadow.camera.right = 180;
  sun.shadow.camera.top = 180;
  sun.shadow.camera.bottom = -180;
  sun.shadow.bias = -0.00025;
  sun.shadow.normalBias = 0.04;
  scene.add(sun);
  var fill = new THREE.DirectionalLight("#9eb8cc", 0.38);
  fill.position.set(-90, 50, -60);
  scene.add(fill);

  function canvasTex(draw, repeat) {
    var c = document.createElement("canvas");
    c.width = 512; c.height = 512;
    draw(c.getContext("2d"), 512);
    var tex = new THREE.CanvasTexture(c);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(repeat, repeat);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    return tex;
  }
  var grassMap = canvasTex(function (g, s) {
    g.fillStyle = "#3d5a34";
    g.fillRect(0, 0, s, s);
    for (var i = 0; i < 9000; i++) {
      var n = 40 + Math.random() * 50;
      g.fillStyle = "rgba(" + (30 + n * 0.3) + "," + (70 + n) + "," + (28 + n * 0.2) + ",0.35)";
      g.fillRect(Math.random() * s, Math.random() * s, 2, 2);
    }
  }, 28);
  var asphaltMap = canvasTex(function (g, s) {
    g.fillStyle = "#2a2d30";
    g.fillRect(0, 0, s, s);
    for (var i = 0; i < 5000; i++) {
      var v = 30 + Math.random() * 28;
      g.fillStyle = "rgba(" + v + "," + v + "," + (v + 2) + ",0.4)";
      g.fillRect(Math.random() * s, Math.random() * s, 2, 1);
    }
  }, 10);
  var concreteMap = canvasTex(function (g, s) {
    g.fillStyle = "#8b8d88";
    g.fillRect(0, 0, s, s);
    for (var i = 0; i < 4000; i++) {
      var v = 120 + Math.random() * 30;
      g.fillStyle = "rgba(" + v + "," + v + "," + (v - 4) + ",0.25)";
      g.fillRect(Math.random() * s, Math.random() * s, 3, 2);
    }
  }, 8);

  var root = window.SMR_parseGlb(bin.buffer);
  var steam = [];
  root.traverse(function (obj) {
    if (!obj.isMesh) return;
    var n = obj.name || "";
    if (n.indexOf("site__terrain") === 0) {
      obj.visible = false;
    } else if (n.indexOf("site__road") === 0 || n.indexOf("site__park") === 0) {
      obj.material = obj.material.clone();
      obj.material.map = asphaltMap;
      obj.material.roughness = 0.88;
    } else if (n.indexOf("site__pad") === 0 || n.indexOf("site__walk") === 0 || n.indexOf("_pad") !== -1) {
      obj.material = obj.material.clone();
      obj.material.map = concreteMap;
    }
    if (n.indexOf("cool_") === 0 && n.indexOf("__rim") !== -1) {
      var plume = new THREE.Mesh(
        new THREE.SphereGeometry(6.4, 18, 14),
        new THREE.MeshStandardMaterial({ color: "#f4f7f8", transparent: true, opacity: 0.42, roughness: 1, depthWrite: false })
      );
      plume.position.copy(obj.position);
      plume.position.y += 8;
      scene.add(plume);
      steam.push({ mesh: plume, base: plume.position.y, phase: Math.random() * 6 });
    }
  });
  var land = new THREE.Mesh(
    new THREE.PlaneGeometry(20000, 20000),
    new THREE.MeshStandardMaterial({ map: grassMap, color: "#6f8d5c", roughness: 0.96, metalness: 0 })
  );
  land.rotation.x = -Math.PI / 2;
  land.position.y = -0.06;
  land.receiveShadow = true;
  scene.add(land);
  scene.add(root);

  var yaw = 0.92, pitch = 0.46, dist = 228;
  var yawT = yaw, pitchT = pitch, distT = dist;
  var target = new THREE.Vector3(0, 8, 6);
  var targetT = target.clone();
  var drag = null, idle = 0, last = performance.now();

  function resize() {
    var w = canvas.clientWidth, h = canvas.clientHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / Math.max(1, h);
    camera.fov = camera.aspect < 0.85 ? 50 : 32;
    camera.updateProjectionMatrix();
  }
  function campusBox(prefix) {
    var box = new THREE.Box3();
    var found = false;
    root.traverse(function (obj) {
      if (!obj.isMesh) return;
      if (!prefix && obj.name.indexOf("site__terrain") === 0) return;
      if (prefix && obj.name.indexOf(prefix) !== 0) return;
      box.expandByObject(obj);
      found = true;
    });
    return found ? box : new THREE.Box3().setFromObject(root);
  }
  function fit(box, close) {
    var size = box.getSize(new THREE.Vector3());
    targetT = box.getCenter(new THREE.Vector3());
    targetT.y = Math.max(6, targetT.y);
    distT = Math.max(close ? 36 : 132, Math.max(size.x, size.z) * (close ? 1.35 : 0.62));
    pitchT = close ? 0.42 : 0.26;
  }
  function focusZone(zone) {
    fit(campusBox(zone.prefix), true);
    Array.prototype.forEach.call(zonesEl.querySelectorAll("button"), function (b) {
      b.classList.toggle("on", b.getAttribute("data-id") === zone.id);
    });
    idle = -8;
  }
  function tick(now) {
    requestAnimationFrame(tick);
    var dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    idle += dt;
    if (!drag && idle > 2.4) yawT += dt * 0.035;
    yaw += (yawT - yaw) * 0.08;
    pitch += (pitchT - pitch) * 0.08;
    dist += (distT - dist) * 0.08;
    target.lerp(targetT, 0.08);
    steam.forEach(function (s) {
      var k = 1 + 0.12 * Math.sin(now * 0.0012 + s.phase);
      s.mesh.scale.set(k, 1.15 + 0.2 * Math.sin(now * 0.001 + s.phase), k);
      s.mesh.position.y = s.base + 1.4 * Math.sin(now * 0.0008 + s.phase);
    });
    var cp = Math.cos(pitch), sp = Math.sin(pitch);
    camera.position.set(
      target.x + dist * Math.sin(yaw) * cp,
      target.y + dist * sp,
      target.z + dist * Math.cos(yaw) * cp
    );
    camera.lookAt(target);
    sky.position.copy(camera.position);
    renderer.render(scene, camera);
  }

  (meta.zones || meta.assets || []).forEach(function (zone) {
    var b = document.createElement("button");
    b.type = "button";
    b.setAttribute("data-id", zone.id);
    b.textContent = zone.label;
    b.onclick = function () { focusZone(zone); };
    zonesEl.appendChild(b);
  });
  document.getElementById("fit").onclick = function () {
    fit(campusBox(), false);
    yawT = 0.92;
    Array.prototype.forEach.call(zonesEl.querySelectorAll("button"), function (b) { b.classList.remove("on"); });
    idle = -4;
  };

  canvas.addEventListener("pointerdown", function (e) {
    drag = { x: e.clientX, y: e.clientY, yaw: yawT, pitch: pitchT, tx: targetT.x, tz: targetT.z, pan: e.shiftKey || e.button === 2 };
    canvas.setPointerCapture(e.pointerId);
    idle = 0;
  });
  canvas.addEventListener("pointermove", function (e) {
    if (!drag) return;
    var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (drag.pan) {
      targetT.x = drag.tx - dx * 0.14 * (dist / 180);
      targetT.z = drag.tz + dy * 0.14 * (dist / 180);
    } else {
      yawT = drag.yaw + dx * 0.006;
      pitchT = Math.max(0.18, Math.min(1.2, drag.pitch + dy * 0.0045));
    }
    idle = 0;
  });
  canvas.addEventListener("pointerup", function () { drag = null; });
  canvas.addEventListener("contextmenu", function (e) { e.preventDefault(); });
  canvas.addEventListener("wheel", function (e) {
    e.preventDefault();
    distT = Math.max(28, Math.min(520, distT * (e.deltaY > 0 ? 1.08 : 0.92)));
    idle = 0;
  }, { passive: false });
  window.addEventListener("resize", resize);
  resize();
  fit(campusBox(), false);
  yaw = yawT = 0.78;
  tick(performance.now());
})();
"""


def main():
    glb_b64 = base64.b64encode(open(GLB, "rb").read()).decode("ascii")
    meta = open(META, encoding="utf-8").read()
    three = open(THREE, encoding="utf-8").read()
    loader = open(LOADER, encoding="utf-8").read()
    html = """<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>SMR kampüs yerleşimi</title>
  <style>
    html, body { margin: 0; height: 100%; background: #0b141b; color: #eef4f7; font-family: "Segoe UI", sans-serif; overflow: hidden; }
    #view { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
    .veil { pointer-events: none; position: absolute; inset: 0; background: linear-gradient(180deg, rgba(8,16,22,.42) 0%, transparent 18%), radial-gradient(120% 90% at 50% 40%, transparent 55%, rgba(8,14,18,.22) 100%); }
    header { position: absolute; top: 22px; left: 24px; right: 24px; display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; pointer-events: none; }
    .brand { pointer-events: auto; }
    .brand strong { display: block; font-size: 22px; letter-spacing: .02em; font-weight: 600; text-shadow: 0 1px 2px rgba(0,0,0,.55), 0 8px 24px rgba(0,0,0,.45); }
    .brand span { display: block; margin-top: 4px; color: #f4f8fa; font-size: 13px; text-shadow: 0 1px 2px rgba(0,0,0,.55), 0 6px 18px rgba(0,0,0,.4); }
    #fit { pointer-events: auto; background: rgba(10,18,24,.55); color: #eef4f7; border: 1px solid rgba(255,255,255,.22); border-radius: 999px; padding: 8px 14px; backdrop-filter: blur(10px); cursor: pointer; }
    #zones { position: absolute; left: 50%; bottom: 22px; transform: translateX(-50%); display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; max-width: min(920px, calc(100% - 32px)); }
    #zones button { background: rgba(10,18,24,.55); color: #eef4f7; border: 1px solid rgba(255,255,255,.18); border-radius: 999px; padding: 7px 12px; backdrop-filter: blur(10px); cursor: pointer; font-size: 12px; }
    #zones button.on { background: rgba(28,78,102,.82); border-color: rgba(140,200,224,.7); }
    .hint { position: absolute; left: 24px; bottom: 24px; color: rgba(238,244,247,.62); font-size: 11px; text-shadow: 0 1px 8px rgba(0,0,0,.4); }
    @media (max-width: 720px) {
      header { top: 14px; left: 14px; right: 14px; }
      .brand strong { font-size: 18px; }
      #zones { bottom: 14px; }
      .hint { display: none; }
    }
  </style>
</head>
<body>
  <canvas id="view"></canvas>
  <div class="veil"></div>
  <header>
    <div class="brand">
      <strong>SMR kampüs yerleşimi</strong>
      <span>Çok teknolojili SMR kampüsü · nükleer ada, soğutma ve şalt</span>
    </div>
    <button type="button" id="fit">Kampüs</button>
  </header>
  <nav id="zones"></nav>
  <p class="hint">Sürükle · Shift kaydır · Tekerlek yaklaş</p>
  <script type="application/json" id="scene-meta">""" + meta + """</script>
  <script type="text/plain" id="scene-glb">""" + glb_b64 + """</script>
  <script>""" + three + """</script>
  <script>""" + loader + """</script>
  <script>""" + VIEWER + """</script>
</body>
</html>
"""
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", OUT, "bytes", os.path.getsize(OUT))


if __name__ == "__main__":
    main()
