(function () {
  "use strict";

  var overlay, canvas, labelsEl, tipEl, legendEl;
  var renderer, scene, camera, root, raycaster, pointer;
  var layout = null, ctxInfo = {}, metaText = "";
  var yaw = 0.72, pitch = 0.92, dist = 180, target = null;
  var drag = null, raf = 0, steam = [], pickables = [], labelAnchors = [];
  var hoverId = null;
  var assets = {}, assetsReady = false, assetsWait = null;
  var ASSET_SIZE = {
    containment: [12.4, 12.4], containment_flat: [12.4, 12.4], containment_micro: [6.2, 6.2],
    reactor_hall: [78, 52], cooling_tower: [20, 20], dry_cooler: [46, 18],
    turbine_hall: [42, 22], admin: [34, 16], control: [24, 18], fuel: [24, 22],
    security: [26, 14], warehouse: [26, 16], electrical: [20, 20], radwaste: [22, 16],
    switchyard: [38, 18], isfsi: [26, 18], tree: [4, 4]
  };
  var ROOM_ASSET = {
    sec: "security", admin: "admin", wh: "warehouse", cr: "control",
    fuel: "fuel", rw: "radwaste", tb: "turbine_hall", el: "electrical",
    swyd: "switchyard", isfsi: "isfsi"
  };

  function t(k) { return (window.SMR_i18n && window.SMR_i18n.t(k)) || k; }
  function lang() { return (window.SMR_i18n && window.SMR_i18n.getLocale()) || "tr"; }

  function mat(color, rough, metal) {
    return new THREE.MeshStandardMaterial({
      color: color, roughness: rough == null ? 0.78 : rough, metalness: metal == null ? 0.08 : metal
    });
  }

  function addMesh(geom, material, x, y, z, cast) {
    var mesh = new THREE.Mesh(geom, material);
    mesh.position.set(x, y, z);
    mesh.castShadow = cast !== false;
    mesh.receiveShadow = true;
    root.add(mesh);
    return mesh;
  }

  function facadeTexture(base, accent) {
    var c = document.createElement("canvas");
    c.width = 128; c.height = 128;
    var g = c.getContext("2d");
    g.fillStyle = base;
    g.fillRect(0, 0, 128, 128);
    g.fillStyle = accent;
    for (var y = 14; y < 118; y += 22) {
      for (var x = 10; x < 118; x += 20) g.fillRect(x, y, 10, 12);
    }
    var tex = new THREE.CanvasTexture(c);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  function groundTexture(marine) {
    var c = document.createElement("canvas");
    c.width = 256; c.height = 256;
    var g = c.getContext("2d");
    g.fillStyle = marine ? "#1a4a62" : "#3d5340";
    g.fillRect(0, 0, 256, 256);
    for (var i = 0; i < 900; i++) {
      g.fillStyle = marine
        ? "rgba(180,220,230," + (0.04 + Math.random() * 0.08) + ")"
        : "rgba(" + (50 + Math.random() * 40) + "," + (70 + Math.random() * 40) + "," + (40 + Math.random() * 20) + ",0.35)";
      g.fillRect(Math.random() * 256, Math.random() * 256, 2 + Math.random() * 4, 2 + Math.random() * 3);
    }
    var tex = new THREE.CanvasTexture(c);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(18, 18);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  function markPick(mesh, room) {
    mesh.userData.room = room;
    pickables.push(mesh);
  }

  function addGableRoof(room, h, color) {
    var rise = Math.max(2.2, Math.min(5.5, Math.min(room.w, room.d) * 0.2));
    var half = room.d / 2;
    var len = Math.hypot(half, rise) + 0.25;
    var ang = Math.atan2(rise, half);
    var roofMat = mat(color, 0.5, 0.24);
    var cx = room.x + room.w / 2;
    var left = addMesh(new THREE.BoxGeometry(room.w + 0.9, 0.22, len), roofMat, cx, h + rise / 2, room.y + half / 2);
    left.rotation.x = ang;
    var right = addMesh(new THREE.BoxGeometry(room.w + 0.9, 0.22, len), roofMat, cx, h + rise / 2, room.y + room.d - half / 2);
    right.rotation.x = -ang;
    addMesh(new THREE.BoxGeometry(room.w + 1.0, 0.16, 0.2), mat("#d9dee2", 0.4, 0.35), cx, h + rise + 0.05, room.y + room.d / 2, false);
  }

  function addHall(room, color, roofColor, h, windows) {
    var cx = room.x + room.w / 2, cz = room.y + room.d / 2;
    var bodyMat = windows
      ? new THREE.MeshStandardMaterial({ map: facadeTexture(color, "#d7e7ef"), roughness: 0.68, metalness: 0.08 })
      : mat(color, 0.74, 0.08);
    if (bodyMat.map) {
      bodyMat.map.repeat.set(Math.max(1, room.w / 8), Math.max(1, h / 4));
    }
    var body = addMesh(new THREE.BoxGeometry(room.w, h, room.d), bodyMat, cx, h / 2, cz);
    markPick(body, room);
    addMesh(new THREE.BoxGeometry(room.w + 0.3, 0.35, room.d + 0.3), mat("#8b918c", 0.85, 0.04), cx, 0.18, cz, false);
    addGableRoof(room, h, roofColor);
    if (windows) {
      addMesh(new THREE.BoxGeometry(2.2, 2.6, 0.18), mat("#2c3a42", 0.4, 0.2), cx, 1.4, room.y + room.d + 0.05, false);
    }
    return body;
  }

  function addContainment(room, tech, outage) {
    var cx = room.x + room.w / 2, cz = room.y + room.d / 2;
    var r = tech === "micro" ? 3.1 : tech === "htgr" ? 5.4 : 6.2;
    var h = tech === "htgr" ? 18 : tech === "micro" ? 6.2 : 13.5;
    var y0 = tech === "ipwr" ? 6.2 : 0;
    var shell = outage ? "#c4a15a" : tech === "micro" ? "#7d8b94" : "#d5dce0";
    var base = addMesh(new THREE.CylinderGeometry(r * 1.18, r * 1.28, 1.6, 32), mat("#9aa3a8", 0.88, 0.04), cx, y0 + 0.8, cz);
    var cyl = addMesh(new THREE.CylinderGeometry(r, r * 1.03, h, 36), mat(shell, 0.55, 0.16), cx, y0 + 1.6 + h / 2, cz);
    markPick(cyl, room);
    markPick(base, room);
    addMesh(new THREE.TorusGeometry(r * 1.01, 0.16, 8, 32), mat("#b7c0c5", 0.45, 0.25), cx, y0 + 1.6 + h * 0.33, cz, false).rotation.x = Math.PI / 2;
    addMesh(new THREE.TorusGeometry(r * 1.01, 0.16, 8, 32), mat("#b7c0c5", 0.45, 0.25), cx, y0 + 1.6 + h * 0.66, cz, false).rotation.x = Math.PI / 2;
    if (tech === "htgr" || tech === "micro") {
      addMesh(new THREE.CylinderGeometry(r * 1.06, r * 1.06, 0.85, 28), mat("#aeb6bb", 0.48, 0.22), cx, y0 + 1.6 + h + 0.3, cz);
    } else {
      var dome = addMesh(new THREE.SphereGeometry(r * 0.98, 32, 20, 0, Math.PI * 2, 0, Math.PI / 2), mat(shell, 0.42, 0.2), cx, y0 + 1.6 + h, cz);
      markPick(dome, room);
    }
    addMesh(new THREE.BoxGeometry(r * 0.7, 2.4, 1.6), mat("#8d969c", 0.7, 0.1), cx + r * 0.85, y0 + 2.4, cz);
    if (tech === "msr" || tech === "sfr") {
      addMesh(new THREE.CylinderGeometry(1.5, 1.5, h * 0.45, 16), mat("#8a9298", 0.38, 0.4), cx + r * 1.35, y0 + 1.4 + h * 0.22, cz);
    }
    labelAnchors.push({ room: room, x: cx, y: y0 + h + r + 5, z: cz, out: !!outage });
  }

  function addIpwrHall(roomsRx) {
    if (!roomsRx.length) return;
    var minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    roomsRx.forEach(function (r) {
      minX = Math.min(minX, r.x); minY = Math.min(minY, r.y);
      maxX = Math.max(maxX, r.x + r.w); maxY = Math.max(maxY, r.y + r.d);
    });
    var hall = { id: "rxhall", name: lang() === "en" ? "Reactor building" : "Reaktör binası", x: minX - 3, y: minY - 3, w: maxX - minX + 6, d: maxY - minY + 6, kind: "rxhall" };
    var body = addMesh(new THREE.BoxGeometry(hall.w, 6.2, hall.d), mat("#c3ccd1", 0.7, 0.1), hall.x + hall.w / 2, 3.1, hall.y + hall.d / 2);
    markPick(body, hall);
    addMesh(new THREE.BoxGeometry(hall.w + 0.4, 0.4, hall.d + 0.4), mat("#9aa3a8", 0.8, 0.06), hall.x + hall.w / 2, 6.3, hall.y + hall.d / 2, false);
    addMesh(new THREE.BoxGeometry(hall.w - 2.6, 0.28, hall.d - 2.6), mat("#2f7390", 0.16, 0.28), hall.x + hall.w / 2, 6.45, hall.y + hall.d / 2, false);
  }

  function addHyperbolicTower(x, z, h, rBase) {
    var rThroat = rBase * 0.56, rTop = rBase * 0.64, yThroat = h * 0.72;
    var pts = [];
    for (var i = 0; i <= 24; i++) {
      var y = (i / 24) * h;
      var r;
      if (y <= yThroat) {
        var u = (yThroat - y) / yThroat;
        r = rThroat + (rBase - rThroat) * u * u;
      } else {
        var v = (y - yThroat) / (h - yThroat);
        r = rThroat + (rTop - rThroat) * v;
      }
      pts.push(new THREE.Vector2(r, y));
    }
    var tower = addMesh(new THREE.LatheGeometry(pts, 36), mat("#e4eaed", 0.78, 0.04), x, 0.2, z);
    tower.material.side = THREE.DoubleSide;
    addMesh(new THREE.TorusGeometry(rTop, 0.28, 8, 28), mat("#c5ced3", 0.5, 0.15), x, h + 0.2, z, false).rotation.x = Math.PI / 2;
    addMesh(new THREE.CylinderGeometry(rBase * 1.08, rBase * 1.16, 1.1, 28), mat("#b7c0c4", 0.86, 0.04), x, 0.55, z);
    for (var p = 0; p < 3; p++) {
      var plume = new THREE.Mesh(
        new THREE.SphereGeometry(rTop * (0.55 + p * 0.18), 14, 12),
        new THREE.MeshStandardMaterial({ color: "#f4f7f8", transparent: true, opacity: 0.34 - p * 0.07, roughness: 1, metalness: 0, depthWrite: false })
      );
      plume.position.set(x, h + 2.4 + p * 2.2, z);
      plume.castShadow = false;
      root.add(plume);
      steam.push({ mesh: plume, base: h + 2.4 + p * 2.2, phase: Math.random() * 6 + p });
    }
    return tower;
  }

  function addDryCoolers(room) {
    var cols = 4, rows = 2;
    var cw = room.w / cols, cd = room.d / rows;
    for (var r = 0; r < rows; r++) {
      for (var c = 0; c < cols; c++) {
        var x = room.x + cw * (c + 0.5), z = room.y + cd * (r + 0.5);
        var bank = addMesh(new THREE.BoxGeometry(cw * 0.78, 3.2, cd * 0.7), mat("#8aa0aa", 0.55, 0.28), x, 2.4, z);
        markPick(bank, room);
        addMesh(new THREE.CylinderGeometry(Math.min(cw, cd) * 0.22, Math.min(cw, cd) * 0.22, 0.35, 16), mat("#d5dee3", 0.4, 0.4), x, 4.2, z);
      }
    }
    labelAnchors.push({ room: room, x: room.x + room.w / 2, y: 7, z: room.y + room.d / 2 });
  }

  function addSwitchyard(room) {
    var pad = addMesh(new THREE.BoxGeometry(room.w, 0.25, room.d), mat("#8b8474", 0.92, 0.02), room.x + room.w / 2, 0.12, room.y + room.d / 2, false);
    markPick(pad, room);
    for (var i = 0; i < 3; i++) {
      var x = room.x + 7 + i * 11, z = room.y + room.d * 0.55;
      addMesh(new THREE.BoxGeometry(5.6, 3.8, 3.8), mat("#6a716c", 0.42, 0.45), x, 2.1, z);
      addMesh(new THREE.BoxGeometry(1.1, 2.6, 3.2), mat("#8a9088", 0.4, 0.4), x - 3.2, 1.6, z);
      addMesh(new THREE.CylinderGeometry(0.22, 0.22, 11, 8), mat("#d5d0c4", 0.35, 0.55), x - 2.6, 5.6, room.y + 3.4);
      addMesh(new THREE.CylinderGeometry(0.22, 0.22, 11, 8), mat("#d5d0c4", 0.35, 0.55), x + 2.6, 5.6, room.y + 3.4);
      addMesh(new THREE.BoxGeometry(5.8, 0.18, 0.18), mat("#ece6d8", 0.3, 0.6), x, 10.9, room.y + 3.4);
      addMesh(new THREE.CylinderGeometry(0.08, 0.08, 4.2, 6), mat("#cfc8b8", 0.35, 0.5), x, 8.6, room.y + 3.4);
    }
    labelAnchors.push({ room: room, x: room.x + room.w / 2, y: 11, z: room.y + room.d / 2 });
  }

  function addIsfsi(room) {
    var pad = addMesh(new THREE.BoxGeometry(room.w, 0.35, room.d), mat("#9a9588", 0.9, 0.03), room.x + room.w / 2, 0.18, room.y + room.d / 2, false);
    markPick(pad, room);
    for (var r = 0; r < 2; r++) {
      for (var c = 0; c < 4; c++) {
        var x = room.x + 4 + c * 6, z = room.y + 5 + r * 8;
        addMesh(new THREE.CylinderGeometry(1.5, 1.6, 4.2, 16), mat("#b7b1a4", 0.7, 0.12), x, 2.4, z);
        addMesh(new THREE.CylinderGeometry(1.65, 1.65, 0.35, 16), mat("#8d877c", 0.6, 0.15), x, 4.6, z);
      }
    }
    labelAnchors.push({ room: room, x: room.x + room.w / 2, y: 7.2, z: room.y + room.d / 2 });
  }

  function addFence(x, z, w, d, color) {
    var postMat = mat(color, 0.55, 0.25);
    var step = 4;
    function post(px, pz) { addMesh(new THREE.BoxGeometry(0.18, 2.6, 0.18), postMat, px, 1.3, pz, false); }
    var i;
    for (i = 0; i <= w; i += step) { post(x + i, z); post(x + i, z + d); }
    for (i = 0; i <= d; i += step) { post(x, z + i); post(x + w, z + i); }
    addMesh(new THREE.BoxGeometry(w, 0.06, 0.06), postMat, x + w / 2, 2.3, z, false);
    addMesh(new THREE.BoxGeometry(w, 0.06, 0.06), postMat, x + w / 2, 2.3, z + d, false);
    addMesh(new THREE.BoxGeometry(0.06, 0.06, d), postMat, x, 2.3, z + d / 2, false);
    addMesh(new THREE.BoxGeometry(0.06, 0.06, d), postMat, x + w, 2.3, z + d / 2, false);
  }

  function addRoad(x, z, w, d) {
    addMesh(new THREE.BoxGeometry(w, 0.08, d), mat("#3a3f44", 0.95, 0.02), x + w / 2, 0.05, z + d / 2, false);
  }

  function disposeRoot() {
    if (!root) return;
    root.traverse(function (obj) {
      if (obj.geometry) obj.geometry.dispose();
      if (obj.material) {
        if (obj.material.map) obj.material.map.dispose();
        obj.material.dispose();
      }
    });
    scene.remove(root);
    root = new THREE.Group();
    scene.add(root);
    steam = [];
    pickables = [];
    labelAnchors = [];
  }

  function loadAssets() {
    if (assetsReady) return Promise.resolve();
    if (assetsWait) return assetsWait;
    var names = Object.keys(ASSET_SIZE);
    assetsWait = Promise.all(names.map(function (name) {
      return window.SMR_loadGlb("assets/twin/" + name + ".glb").then(function (group) {
        assets[name] = group;
      });
    })).then(function () { assetsReady = true; });
    return assetsWait;
  }

  function cloneAsset(name, tint) {
    var group = assets[name].clone(true);
    group.traverse(function (obj) {
      if (!obj.isMesh) return;
      obj.material = obj.material.clone();
      if (tint) obj.material.color.lerp(new THREE.Color(tint), 0.45);
      obj.castShadow = true;
      obj.receiveShadow = true;
    });
    return group;
  }

  function placeAsset(name, x, z, sx, sy, sz, room, y, tint) {
    var group = cloneAsset(name, tint);
    group.position.set(x, y || 0, z);
    group.scale.set(sx == null ? 1 : sx, sy == null ? 1 : sy, sz == null ? 1 : sz);
    if (room) {
      group.traverse(function (obj) {
        if (!obj.isMesh) return;
        obj.userData.room = room;
        pickables.push(obj);
      });
    }
    root.add(group);
    return group;
  }

  function buildSceneProcedural() {
    disposeRoot();
    var marine = (ctxInfo.deploy || layout.deploy) === "marine";
    var cool = ctxInfo.cool || layout.cool || "wet";
    var tech = ctxInfo.tech || layout.tech || "ipwr";
    var outMods = ctxInfo.outMods || [];
    var siteW = layout.w + 28, siteD = layout.h + 28;
    var ground = new THREE.Mesh(
      new THREE.PlaneGeometry(marine ? siteW + 80 : siteW + 40, marine ? siteD + 80 : siteD + 40),
      new THREE.MeshStandardMaterial({ map: groundTexture(marine), roughness: 0.95, metalness: 0.02 })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.set(layout.w / 2, marine ? -1.4 : -0.02, layout.h / 2);
    ground.receiveShadow = true;
    root.add(ground);

    if (marine) {
      addMesh(new THREE.BoxGeometry(layout.w + 10, 2.2, layout.h + 10), mat("#3d4650", 0.55, 0.35), layout.w / 2, -0.4, layout.h / 2);
      addMesh(new THREE.BoxGeometry(layout.w + 8, 0.35, layout.h + 8), mat("#6d675c", 0.8, 0.08), layout.w / 2, 0.8, layout.h / 2, false);
    } else {
      addMesh(new THREE.BoxGeometry(layout.w + 8, 0.18, layout.h + 8), mat("#6a6f62", 0.92, 0.02), layout.w / 2, 0.02, layout.h / 2, false);
    }

    addRoad(-2, 18, layout.w + 8, 5);
    addRoad(layout.w * 0.42, 18, 5, layout.h - 10);

    var roomsRx = layout.rooms.filter(function (r) { return r.kind === "rx"; });
    if (tech === "ipwr") addIpwrHall(roomsRx);

    layout.rooms.forEach(function (room) {
      var cx = room.x + room.w / 2, cz = room.y + room.d / 2;
      if (room.kind === "rx") {
        var idx = +room.id.replace("rx", "");
        addContainment(room, tech, outMods.indexOf(idx) >= 0);
        return;
      }
      if (room.kind === "cool") {
        if (cool === "dry") addDryCoolers(room);
        else {
          addHyperbolicTower(room.x + 12, cz, 30, 9.4);
          addHyperbolicTower(room.x + 32, cz, 28, 8.6);
          labelAnchors.push({ room: room, x: cx, y: 36, z: cz });
        }
        return;
      }
      if (room.kind === "swyd") { addSwitchyard(room); return; }
      if (room.kind === "isfsi") { addIsfsi(room); return; }
      if (room.kind === "tb") {
        addHall(room, "#7d9a90", "#5d746c", 12.5, false);
        addMesh(new THREE.CylinderGeometry(1.3, 1.6, 18, 18), mat("#d5dde1", 0.55, 0.18), room.x + room.w - 4.5, 16, cz);
        addMesh(new THREE.BoxGeometry(room.w * 0.28, 6, 5), mat("#6d8880", 0.7, 0.1), room.x + 6, 3, room.y + room.d + 2.4);
        labelAnchors.push({ room: room, x: cx, y: 20, z: cz });
        return;
      }
      var h = room.h3 + (room.kind === "fuel" ? 4 : 2);
      var windows = room.kind === "admin" || room.kind === "cr" || room.kind === "sec";
      var roof = room.kind === "fuel" ? "#6d5a86" : room.kind === "el" ? "#8a5a38" : "#5c6560";
      addHall(room, room.fill, roof, h, windows);
      labelAnchors.push({ room: room, x: cx, y: h + 4.2, z: cz });
    });

    if (layout.pa) addFence(layout.pa.x, layout.pa.y, layout.pa.w, layout.pa.d, "#c9b27a");
    addFence(-6, -6, layout.w + 12, layout.h + 12, "#8a9398");
    if (!marine) {
      for (var t = 0; t < 28; t++) {
        var ang = (t / 28) * Math.PI * 2;
        var tx = layout.w / 2 + Math.cos(ang) * (layout.w * 0.62 + 10);
        var tz = layout.h / 2 + Math.sin(ang) * (layout.h * 0.62 + 10);
        addMesh(new THREE.CylinderGeometry(0.28, 0.38, 2.2, 6), mat("#5a4634", 0.9, 0.02), tx, 1.1, tz, false);
        addMesh(new THREE.ConeGeometry(1.8 + (t % 3) * 0.3, 4.4, 7), mat(t % 2 ? "#2f5a38" : "#3a6840", 0.88, 0.02), tx, 4.2, tz);
      }
    }

    var box = new THREE.Box3().setFromObject(root);
    target = box.getCenter(new THREE.Vector3());
    target.y = 4;
  }

  function buildScene() {
    if (!assetsReady) {
      buildSceneProcedural();
      return;
    }
    disposeRoot();
    var marine = (ctxInfo.deploy || layout.deploy) === "marine";
    var cool = ctxInfo.cool || layout.cool || "wet";
    var tech = ctxInfo.tech || layout.tech || "ipwr";
    var outMods = ctxInfo.outMods || [];
    var siteW = layout.w + 28, siteD = layout.h + 28;
    var ground = new THREE.Mesh(
      new THREE.PlaneGeometry(marine ? siteW + 80 : siteW + 40, marine ? siteD + 80 : siteD + 40),
      new THREE.MeshStandardMaterial({ map: groundTexture(marine), roughness: 0.95, metalness: 0.02 })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.set(layout.w / 2, marine ? -1.4 : -0.02, layout.h / 2);
    ground.receiveShadow = true;
    root.add(ground);

    var deckY = 0;
    if (marine) {
      addMesh(new THREE.BoxGeometry(layout.w + 10, 2.2, layout.h + 10), mat("#3d4650", 0.55, 0.35), layout.w / 2, -0.4, layout.h / 2);
      addMesh(new THREE.BoxGeometry(layout.w + 8, 0.35, layout.h + 8), mat("#6d675c", 0.8, 0.08), layout.w / 2, 0.8, layout.h / 2, false);
      deckY = 1.0;
    } else {
      addMesh(new THREE.BoxGeometry(layout.w + 8, 0.18, layout.h + 8), mat("#6a6f62", 0.92, 0.02), layout.w / 2, 0.02, layout.h / 2, false);
    }

    addRoad(-2, 18, layout.w + 8, 5);
    addRoad(layout.w * 0.42, 18, 5, layout.h - 10);

    var roomsRx = layout.rooms.filter(function (r) { return r.kind === "rx"; });
    var hallTop = deckY;
    if (tech === "ipwr" && roomsRx.length) {
      var minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
      roomsRx.forEach(function (r) {
        minX = Math.min(minX, r.x); minY = Math.min(minY, r.y);
        maxX = Math.max(maxX, r.x + r.w); maxY = Math.max(maxY, r.y + r.d);
      });
      var hall = { id: "rxhall", name: lang() === "en" ? "Reactor building" : "Reaktör binası", kind: "rxhall", x: minX - 3, y: minY - 3, w: maxX - minX + 6, d: maxY - minY + 6 };
      placeAsset("reactor_hall", hall.x + hall.w / 2, hall.y + hall.d / 2, hall.w / 78, 1, hall.d / 52, hall, deckY);
      hallTop = deckY + 6.5;
    }

    layout.rooms.forEach(function (room) {
      var cx = room.x + room.w / 2, cz = room.y + room.d / 2;
      if (room.kind === "rx") {
        var idx = +room.id.replace("rx", "");
        var key = tech === "micro" ? "containment_micro" : (tech === "htgr" || tech === "micro") ? "containment_flat" : "containment";
        if (tech === "htgr") key = "containment_flat";
        var tint = outMods.indexOf(idx) >= 0 ? "#c4a15a" : null;
        var s = tech === "micro" ? 1 : 1;
        placeAsset(key, cx, cz, s, s, s, room, hallTop, tint);
        labelAnchors.push({ room: room, x: cx, y: hallTop + (tech === "micro" ? 10 : 22), z: cz, out: outMods.indexOf(idx) >= 0 });
        return;
      }
      if (room.kind === "cool") {
        if (cool === "dry") {
          placeAsset("dry_cooler", cx, cz, room.w / 46, 1, room.d / 18, room, deckY);
          labelAnchors.push({ room: room, x: cx, y: deckY + 8, z: cz });
        } else {
          placeAsset("cooling_tower", room.x + 12, cz, 1, 1, 1, room, deckY);
          placeAsset("cooling_tower", room.x + 32, cz, 0.92, 0.92, 0.92, room, deckY);
          [[room.x + 12, 30], [room.x + 32, 28]].forEach(function (tw) {
            var plume = new THREE.Mesh(
              new THREE.SphereGeometry(3.2, 12, 10),
              new THREE.MeshStandardMaterial({ color: "#f4f7f8", transparent: true, opacity: 0.3, roughness: 1, depthWrite: false })
            );
            plume.position.set(tw[0], deckY + tw[1] + 2.5, cz);
            root.add(plume);
            steam.push({ mesh: plume, base: deckY + tw[1] + 2.5, phase: Math.random() * 6 });
          });
          labelAnchors.push({ room: room, x: cx, y: deckY + 36, z: cz });
        }
        return;
      }
      var asset = ROOM_ASSET[room.kind];
      if (!asset) return;
      var size = ASSET_SIZE[asset];
      placeAsset(asset, cx, cz, room.w / size[0], 1, room.d / size[1], room, deckY);
      labelAnchors.push({ room: room, x: cx, y: deckY + 16, z: cz });
    });

    if (layout.pa) addFence(layout.pa.x, layout.pa.y, layout.pa.w, layout.pa.d, "#c9b27a");
    addFence(-6, -6, layout.w + 12, layout.h + 12, "#8a9398");
    if (!marine) {
      for (var t = 0; t < 28; t++) {
        var ang = (t / 28) * Math.PI * 2;
        var tx = layout.w / 2 + Math.cos(ang) * (layout.w * 0.62 + 10);
        var tz = layout.h / 2 + Math.sin(ang) * (layout.h * 0.62 + 10);
        placeAsset("tree", tx, tz, 1, 1, 1, null, 0);
      }
    }

    var box = new THREE.Box3().setFromObject(root);
    target = box.getCenter(new THREE.Vector3());
    target.y = 4;
  }

  function fitCamera() {
    if (!root || !camera) return;
    var box = new THREE.Box3().setFromObject(root);
    var size = box.getSize(new THREE.Vector3());
    var span = Math.max(size.x, size.z, layout.w, layout.h, 40);
    if (!isFinite(span) || span > Math.max(layout.w, layout.h) * 3) span = Math.max(layout.w, layout.h, 80);
    dist = Math.max(70, Math.min(280, span * 1.15));
    yaw = 0.72;
    pitch = 0.92;
    target = box.getCenter(new THREE.Vector3());
    target.y = 4;
  }

  function updateCamera() {
    var cp = Math.cos(pitch), sp = Math.sin(pitch);
    camera.position.set(
      target.x + dist * Math.sin(yaw) * cp,
      target.y + dist * sp,
      target.z + dist * Math.cos(yaw) * cp
    );
    camera.lookAt(target);
  }

  function updateLabels() {
    if (!labelsEl || !camera) return;
    var w = canvas.clientWidth, h = canvas.clientHeight;
    var html = "";
    labelAnchors.forEach(function (a) {
      if (hoverId !== a.room.id && !a.out) return;
      var v = new THREE.Vector3(a.x, a.y, a.z).project(camera);
      if (v.z > 1) return;
      var x = (v.x * 0.5 + 0.5) * w;
      var y = (-v.y * 0.5 + 0.5) * h;
      if (x < -40 || y < -20 || x > w + 40 || y > h + 20) return;
      html += '<div class="twin-label' + (a.out ? " out" : "") + '" style="left:' + x + "px;top:" + y + 'px">' + a.room.name + "</div>";
    });
    labelsEl.innerHTML = html;
  }

  function fillLegend() {
    if (!legendEl) return;
    legendEl.innerHTML = [
      ["#c5ced4", t("twin.legend.rx")],
      ["#5b8aa8", t("twin.legend.ni")],
      ["#3d9a72", t("twin.legend.ci")],
      ["#cfd6da", t("twin.legend.cool")],
      ["#d4c49a", t("twin.legend.swyd")],
      ["#c4a15a", t("twin.legend.out")]
    ].map(function (row) {
      return "<span><i style=\"background:" + row[0] + "\"></i>" + row[1] + "</span>";
    }).join("");
  }

  function resize() {
    if (!renderer || !canvas) return;
    var w = canvas.clientWidth || 800, h = canvas.clientHeight || 600;
    renderer.setSize(w, h, false);
    camera.aspect = w / Math.max(1, h);
    camera.updateProjectionMatrix();
  }

  function tick(now) {
    if (!overlay || overlay.hidden) { raf = 0; return; }
    raf = requestAnimationFrame(tick);
    var tsec = now * 0.001;
    steam.forEach(function (s) {
      s.mesh.position.y = s.base + Math.sin(tsec * 0.7 + s.phase) * 0.8;
      s.mesh.scale.setScalar(1 + 0.08 * Math.sin(tsec + s.phase));
      s.mesh.material.opacity = 0.2 + 0.1 * (0.5 + 0.5 * Math.sin(tsec * 0.8 + s.phase));
    });
    try {
      updateCamera();
      renderer.render(scene, camera);
      updateLabels();
    } catch (err) {
      document.getElementById("twinMeta").textContent = metaText + " · " + (err && err.message ? err.message : err);
    }
  }

  function pick(ev) {
    if (!raycaster || !camera) return;
    var rect = canvas.getBoundingClientRect();
    pointer.x = ((ev.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((ev.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);
    var hits = raycaster.intersectObjects(pickables, false);
    var room = hits.length ? hits[0].object.userData.room : null;
    hoverId = room ? room.id : null;
    if (!tipEl) return;
    if (!room) { tipEl.hidden = true; return; }
    tipEl.hidden = false;
    tipEl.textContent = room.name;
    tipEl.style.left = (ev.clientX - rect.left + 14) + "px";
    tipEl.style.top = (ev.clientY - rect.top + 58) + "px";
  }

  function ensureRenderer() {
    if (renderer) return true;
    if (!window.THREE) return false;
    canvas = document.getElementById("twinCanvas");
    renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    scene = new THREE.Scene();
    scene.background = new THREE.Color("#b7c9d4");
    scene.fog = new THREE.Fog("#b7c9d4", 420, 1100);
    camera = new THREE.PerspectiveCamera(46, 1, 0.5, 2400);
    root = new THREE.Group();
    scene.add(root);
    scene.add(new THREE.HemisphereLight("#e7f1f6", "#5a624c", 0.72));
    var sun = new THREE.DirectionalLight("#fff1d6", 1.7);
    sun.position.set(80, 120, 40);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -160;
    sun.shadow.camera.right = 160;
    sun.shadow.camera.top = 160;
    sun.shadow.camera.bottom = -160;
    scene.add(sun);
    raycaster = new THREE.Raycaster();
    pointer = new THREE.Vector2();
    target = new THREE.Vector3();
    return true;
  }

  function bind() {
    canvas.addEventListener("pointerdown", function (e) {
      drag = { x: e.clientX, y: e.clientY, yaw: yaw, pitch: pitch, tx: target.x, tz: target.z, pan: e.shiftKey || e.button === 2 };
      canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener("pointermove", function (e) {
      pick(e);
      if (!drag) return;
      var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (drag.pan) {
        target.x = drag.tx - dx * 0.08 * (dist / 180);
        target.z = drag.tz - dy * 0.08 * (dist / 180);
      } else {
        yaw = drag.yaw + dx * 0.008;
        pitch = Math.max(0.28, Math.min(1.28, drag.pitch + dy * 0.006));
      }
    });
    canvas.addEventListener("pointerup", function () { drag = null; });
    canvas.addEventListener("pointerleave", function () { if (tipEl) tipEl.hidden = true; });
    canvas.addEventListener("contextmenu", function (e) { e.preventDefault(); });
    canvas.addEventListener("wheel", function (e) {
      e.preventDefault();
      dist = Math.max(28, Math.min(420, dist * (e.deltaY > 0 ? 1.08 : 0.92)));
    }, { passive: false });
    window.addEventListener("resize", function () {
      if (overlay && !overlay.hidden) resize();
    });
    document.getElementById("twinFit").onclick = fitCamera;
  }

  window.SMR_twin = {
    open: function (nextLayout, meta, nextCtx) {
      layout = nextLayout || { rooms: [], w: 80, h: 80 };
      ctxInfo = nextCtx || {};
      metaText = meta || "";
      overlay = document.getElementById("twinOverlay");
      labelsEl = document.getElementById("twinLabels");
      tipEl = document.getElementById("twinTip");
      legendEl = document.getElementById("twinLegend");
      document.getElementById("twinMeta").textContent = metaText;
      overlay.hidden = false;
      if (!ensureRenderer()) {
        document.getElementById("twinMeta").textContent = metaText + " · WebGL";
        return;
      }
      if (!canvas._bound) {
        canvas._bound = true;
        bind();
      }
      fillLegend();
      resize();
      document.getElementById("twinMeta").textContent = metaText + (lang() === "en" ? " · loading Blender models" : " · Blender modelleri yükleniyor");
      loadAssets().then(function () {
        document.getElementById("twinMeta").textContent = metaText;
        buildScene();
        fitCamera();
      }).catch(function (err) {
        document.getElementById("twinMeta").textContent = metaText + " · " + (err && err.message ? err.message : err);
        try { buildSceneProcedural(); fitCamera(); } catch (e2) {}
      });
      if (!raf) raf = requestAnimationFrame(tick);
    },
    close: function () {
      document.getElementById("twinOverlay").hidden = true;
      if (tipEl) tipEl.hidden = true;
      if (labelsEl) labelsEl.innerHTML = "";
    }
  };
})();
