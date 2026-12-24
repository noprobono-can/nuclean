# Mobil mikroreaktör ikizini tek başına açılan HTML dosyasına gömer.
import base64
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLB = os.path.join(ROOT, "assets", "twin", "smr_mobile.glb")
THREE = os.path.join(ROOT, "three.min.js")
LOADER = os.path.join(ROOT, "glb-loader.js")
OUT = os.path.join(ROOT, "smr-mobil.html")

VIEWER = r"""
(function () {
  var canvas = document.getElementById("view");
  var raw = document.getElementById("scene-glb").textContent.trim();
  var bin = Uint8Array.from(atob(raw), function (c) { return c.charCodeAt(0); });
  var renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.06;
  var scene = new THREE.Scene();
  scene.fog = new THREE.Fog("#c9d5d4", 78, 210);
  var camera = new THREE.PerspectiveCamera(36, 1, 0.2, 800);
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
  var sky = new THREE.Mesh(
    new THREE.SphereGeometry(420, 32, 20),
    new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide, fog: false, depthWrite: false, depthTest: false })
  );
  sky.frustumCulled = false;
  sky.renderOrder = -1000;
  scene.add(sky);
  scene.add(new THREE.HemisphereLight("#e7f0f4", "#6a5a40", 0.72));
  var sun = new THREE.DirectionalLight("#ffe2b8", 2.15);
  sun.position.set(28, 42, 18);
  sun.castShadow = true;
  sun.shadow.bias = -0.00035;
  sun.shadow.normalBias = 0.045;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.near = 4;
  sun.shadow.camera.far = 160;
  sun.shadow.camera.left = -60;
  sun.shadow.camera.right = 60;
  sun.shadow.camera.top = 60;
  sun.shadow.camera.bottom = -60;
  scene.add(sun);

  function canvasTex(draw, repeat) {
    var c = document.createElement("canvas");
    c.width = 256;
    c.height = 256;
    draw(c.getContext("2d"), 256);
    var tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(repeat, repeat);
    tex.anisotropy = 8;
    return tex;
  }
  var dirtMap = canvasTex(function (g, s) {
    g.fillStyle = "#8a7354";
    g.fillRect(0, 0, s, s);
    for (var i = 0; i < 1800; i++) {
      var n = 90 + Math.floor(Math.random() * 50);
      g.fillStyle = "rgba(" + n + "," + (n - 18) + "," + (n - 42) + ",0.35)";
      g.fillRect(Math.random() * s, Math.random() * s, 2, 2);
    }
  }, 28);
  var roadMap = canvasTex(function (g, s) {
    g.fillStyle = "#3a3a38";
    g.fillRect(0, 0, s, s);
    for (var i = 0; i < 900; i++) {
      var n = 40 + Math.floor(Math.random() * 28);
      g.fillStyle = "rgba(" + n + "," + n + "," + (n - 2) + ",0.4)";
      g.fillRect(Math.random() * s, Math.random() * s, 2, 2);
    }
  }, 18);
  var padMap = canvasTex(function (g, s) {
    g.fillStyle = "#8d8778";
    g.fillRect(0, 0, s, s);
    for (var i = 0; i < 1200; i++) {
      var n = 110 + Math.floor(Math.random() * 40);
      g.fillStyle = "rgba(" + n + "," + (n - 6) + "," + (n - 16) + ",0.35)";
      g.fillRect(Math.random() * s, Math.random() * s, 2, 2);
    }
  }, 8);

  var root = window.SMR_parseGlb(bin.buffer);
  root.traverse(function (obj) {
    if (!obj.isMesh || !obj.material) return;
    var n = obj.name || "";
    if (!obj.geometry.getAttribute("uv") && obj.geometry.getAttribute("position")) {
      var pos = obj.geometry.getAttribute("position");
      var uv = new Float32Array(pos.count * 2);
      for (var i = 0; i < pos.count; i++) {
        uv[i * 2] = pos.getX(i) * 0.04;
        uv[i * 2 + 1] = pos.getZ(i) * 0.04;
      }
      obj.geometry.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    }
    if (n === "ground_terrain") {
      obj.material.map = dirtMap;
      obj.material.color.set("#ffffff");
      obj.material.needsUpdate = true;
    } else if (n === "ground_road") {
      obj.material.map = roadMap;
      obj.material.color.set("#ffffff");
      obj.material.needsUpdate = true;
    } else if (n === "ground_pad") {
      obj.material.map = padMap;
      obj.material.color.set("#ffffff");
      obj.material.needsUpdate = true;
    }
  });
  scene.add(root);
  var labels = [
    { id: "rx", text: "Reaktör modülü", pos: new THREE.Vector3(12.2, 3.4, -13.2) },
    { id: "pwr", text: "Güç dönüşümü", pos: new THREE.Vector3(20.0, 3.4, -13.2) },
    { id: "ctrl", text: "Kontrol", pos: new THREE.Vector3(12.2, 3.4, -7.0) },
    { id: "aux", text: "Yardımcı sistemler", pos: new THREE.Vector3(20.0, 3.4, -7.0) }
  ];
  var labelLayer = document.getElementById("labels");
  labels.forEach(function (item) {
    var el = document.createElement("span");
    el.className = "tag";
    el.textContent = item.text;
    labelLayer.appendChild(el);
    item.el = el;
  });
  var mode = "konvoy";
  var yaw = 0.92, pitch = 0.4, dist = 44;
  var yawT = yaw, pitchT = pitch, distT = dist;
  var target = new THREE.Vector3(-8, 1.6, 18);
  var targetT = target.clone();
  var drag = null;
  var projected = new THREE.Vector3();

  function setMode(next) {
    mode = next;
    root.traverse(function (obj) {
      if (!obj.isMesh) return;
      var n = obj.name || "";
      if (n.indexOf("convoy_") === 0) obj.visible = mode === "konvoy";
      else if (n.indexOf("park_") === 0) obj.visible = mode !== "konvoy";
      else if (n.indexOf("placed_") === 0 || n.indexOf("link_") === 0) obj.visible = mode !== "konvoy";
      else obj.visible = true;
    });
    var portrait = camera.aspect < 0.85;
    if (mode === "konvoy") {
      targetT.set(-6, 1.8, 18);
      distT = portrait ? 58 : 40;
      pitchT = 0.36;
      yawT = 0.78;
    } else {
      targetT.set(portrait ? 14 : 8, 1.7, portrait ? -4 : 2);
      distT = portrait ? 64 : 46;
      pitchT = 0.46;
      yawT = 0.62;
    }
    Array.prototype.forEach.call(document.querySelectorAll("[data-mode]"), function (b) {
      b.classList.toggle("on", b.getAttribute("data-mode") === mode);
    });
    document.getElementById("modeNote").textContent = mode === "konvoy"
      ? "Dört konteyner ayrı kamyonlarda yolda. Sistem bu evrede güç üretmez."
      : "Konteynerler sahaya indirilir, birbirine ve yüke bağlanır. Planlama görselidir.";
    labelLayer.hidden = mode === "konvoy";
  }

  function resize() {
    var w = canvas.clientWidth, h = canvas.clientHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / Math.max(1, h);
    camera.fov = camera.aspect < 0.85 ? 48 : 36;
    camera.updateProjectionMatrix();
    setMode(mode);
  }
  function tick() {
    requestAnimationFrame(tick);
    yaw += (yawT - yaw) * 0.08;
    pitch += (pitchT - pitch) * 0.08;
    dist += (distT - dist) * 0.08;
    target.lerp(targetT, 0.08);
    var cp = Math.cos(pitch), sp = Math.sin(pitch);
    camera.position.set(
      target.x + dist * Math.sin(yaw) * cp,
      target.y + dist * sp,
      target.z + dist * Math.cos(yaw) * cp
    );
    camera.lookAt(target);
    sky.position.copy(camera.position);
    if (mode !== "konvoy") {
      var w = canvas.clientWidth, h = canvas.clientHeight;
      labels.forEach(function (item) {
        projected.copy(item.pos).project(camera);
        var on = projected.z < 1;
        item.el.style.display = on ? "block" : "none";
        item.el.style.left = ((projected.x * 0.5 + 0.5) * w) + "px";
        item.el.style.top = ((-projected.y * 0.5 + 0.5) * h) + "px";
      });
    }
    renderer.render(scene, camera);
  }

  document.querySelectorAll("[data-mode]").forEach(function (b) {
    b.onclick = function () { setMode(b.getAttribute("data-mode")); };
  });
  canvas.addEventListener("pointerdown", function (e) {
    drag = { x: e.clientX, y: e.clientY, yaw: yawT, pitch: pitchT, tx: targetT.x, tz: targetT.z, pan: e.shiftKey || e.button === 2 };
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener("pointermove", function (e) {
    if (!drag) return;
    var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (drag.pan) {
      targetT.x = drag.tx - dx * 0.04;
      targetT.z = drag.tz + dy * 0.04;
    } else {
      yawT = drag.yaw + dx * 0.006;
      pitchT = Math.max(0.16, Math.min(1.15, drag.pitch + dy * 0.0045));
    }
  });
  canvas.addEventListener("pointerup", function () { drag = null; });
  canvas.addEventListener("contextmenu", function (e) { e.preventDefault(); });
  canvas.addEventListener("wheel", function (e) {
    e.preventDefault();
    distT = Math.max(12, Math.min(90, distT * (e.deltaY > 0 ? 1.08 : 0.92)));
  }, { passive: false });
  window.addEventListener("resize", resize);
  resize();
  setMode("konvoy");
  tick();
})();
"""


def main():
    glb_b64 = base64.b64encode(open(GLB, "rb").read()).decode("ascii")
    three = open(THREE, encoding="utf-8").read()
    loader = open(LOADER, encoding="utf-8").read()
    html = """<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Mobil mikroreaktör ikizi</title>
  <style>
    html, body { margin: 0; height: 100%; background: #10160f; color: #eef3ea; font-family: "Segoe UI", sans-serif; overflow: hidden; }
    #view { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
    header { position: absolute; top: 18px; left: 20px; right: 20px; display: flex; justify-content: space-between; gap: 16px; pointer-events: none; }
    .brand { pointer-events: auto; }
    .brand a { color: #d7e4c8; font-size: 12px; text-decoration: none; }
    .brand strong { display: block; margin-top: 4px; font-size: 22px; text-shadow: 0 2px 14px rgba(0,0,0,.45); }
    .brand span { display: block; margin-top: 4px; max-width: 560px; color: #f3f6f1; font-size: 13px; text-shadow: 0 1px 10px rgba(0,0,0,.45); }
    .modes { pointer-events: auto; display: flex; gap: 8px; }
    #labels { position: absolute; inset: 0; pointer-events: none; }
    #labels[hidden] { display: none; }
    .tag { position: absolute; transform: translate(-50%, -120%); padding: 3px 8px; border-radius: 999px; background: rgba(12,18,12,.72); color: #eef3ea; font-size: 11px; white-space: nowrap; border: 1px solid rgba(255,255,255,.18); }
    .modes button, .note { background: rgba(12,18,12,.62); color: #eef3ea; border: 1px solid rgba(255,255,255,.2); border-radius: 999px; padding: 8px 12px; }
    .modes button { cursor: pointer; }
    .modes button.on { background: rgba(62,86,48,.9); }
    aside { position: absolute; left: 20px; bottom: 20px; width: min(360px, calc(100% - 40px)); padding: 14px 16px; background: rgba(12,18,12,.7); border: 1px solid rgba(255,255,255,.16); border-radius: 14px; }
    aside h2 { margin: 0 0 8px; font-size: 14px; }
    aside p, aside li { margin: 0; color: #d5ddd0; font-size: 12px; line-height: 1.45; }
    aside ul { margin: 8px 0 0; padding-left: 18px; }
    .note { position: absolute; right: 20px; bottom: 20px; max-width: 340px; border-radius: 12px; font-size: 12px; line-height: 1.4; }
    @media (max-width: 720px) {
      header { flex-direction: column; }
      aside { display: none; }
      .note { left: 16px; right: 16px; max-width: none; }
      .tag { display: none !important; }
    }
  </style>
</head>
<body>
  <canvas id="view"></canvas>
  <div id="labels" hidden></div>
  <header>
    <div class="brand">
      <a href="index.html">Simülatöre dön</a>
      <strong>Mobil mikroreaktör ikizi</strong>
      <span>Project Pele kamuya açık taşıma kavramı · dört adet 20 ft ISO konteyner · kamyon konuşlanması</span>
    </div>
    <div class="modes">
      <button type="button" data-mode="konvoy">Konvoy</button>
      <button type="button" data-mode="saha">Saha</button>
    </div>
  </header>
  <aside>
    <h2>Kamyon üzerinde nasıl kuruluyor</h2>
    <p>ABD Savunma Bakanlığı’nın Project Pele prototipi, santrali tek parça halinde kamyon kasasına bağlamaz. Reaktör ve yan sistemler dört standart 20 ft konteynere ayrılır. Konteynerler kamyon, tren, gemi veya C-17 ile taşınır.</p>
    <ul>
      <li>Reaktör modülü</li>
      <li>Güç dönüşümü ve ısı değiştirici</li>
      <li>Kontrol modülü</li>
      <li>Yardımcı sistemler</li>
    </ul>
    <p style="margin-top:8px">Kamuya açık hedef: söküm ve taşımaya hazırlık bir haftanın altında, varıştan sonra sahada kurulum birkaç gün. Ordu Janus programı ise üs içinde sabit mikroreaktör kurulumudur.</p>
  </aside>
  <p class="note" id="modeNote"></p>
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
