(function () {
  "use strict";

  function readAccessor(json, bin, index) {
    var acc = json.accessors[index];
    var view = json.bufferViews[acc.bufferView];
    var offset = (view.byteOffset || 0) + (acc.byteOffset || 0);
    var comps = acc.type === "SCALAR" ? 1 : acc.type === "VEC2" ? 2 : acc.type === "VEC3" ? 3 : 4;
    var Typed = acc.componentType === 5126 ? Float32Array
      : acc.componentType === 5125 ? Uint32Array
      : acc.componentType === 5123 ? Uint16Array
      : Uint8Array;
    var count = acc.count * comps;
    var bytes = count * Typed.BYTES_PER_ELEMENT;
    var slice = bin.slice(offset, offset + bytes);
    return new Typed(slice);
  }

  function materialFrom(json, index) {
    var src = (json.materials && json.materials[index]) || {};
    var pbr = src.pbrMetallicRoughness || {};
    var c = pbr.baseColorFactor || [0.8, 0.8, 0.8, 1];
    var name = src.name || "";
    var glass = name === "glass";
    var water = name === "pool" || name === "water";
    var mat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(c[0], c[1], c[2]),
      roughness: water ? 0.06 : (pbr.roughnessFactor == null ? 0.7 : pbr.roughnessFactor),
      metalness: water ? 0.55 : (pbr.metallicFactor == null ? 0.05 : pbr.metallicFactor),
      side: src.doubleSided || glass ? THREE.DoubleSide : THREE.FrontSide,
      transparent: glass,
      opacity: glass ? 0.42 : 1,
      depthWrite: !glass
    });
    mat.name = name;
    return mat;
  }

  function parseGlb(buffer) {
    var view = new DataView(buffer);
    if (view.getUint32(0, true) !== 0x46546c67) throw new Error("GLB");
    var jsonLen = view.getUint32(12, true);
    var json = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, jsonLen)));
    var binOffset = 20 + jsonLen;
    var binLen = view.getUint32(binOffset, true);
    var bin = buffer.slice(binOffset + 8, binOffset + 8 + binLen);
    var group = new THREE.Group();
    var mats = (json.materials || []).map(function (_, i) { return materialFrom(json, i); });
    (json.nodes || []).forEach(function (node) {
      if (node.mesh == null) return;
      var meshDef = json.meshes[node.mesh];
      meshDef.primitives.forEach(function (prim) {
        var geom = new THREE.BufferGeometry();
        var pos = readAccessor(json, bin, prim.attributes.POSITION);
        geom.setAttribute("position", new THREE.BufferAttribute(pos, 3));
        if (prim.attributes.NORMAL != null) {
          geom.setAttribute("normal", new THREE.BufferAttribute(readAccessor(json, bin, prim.attributes.NORMAL), 3));
        } else {
          geom.computeVertexNormals();
        }
        if (prim.attributes.TEXCOORD_0 != null) {
          geom.setAttribute("uv", new THREE.BufferAttribute(readAccessor(json, bin, prim.attributes.TEXCOORD_0), 2));
        }
        if (prim.indices != null) geom.setIndex(new THREE.BufferAttribute(readAccessor(json, bin, prim.indices), 1));
        var mesh = new THREE.Mesh(geom, mats[prim.material] || materialFrom(json, -1));
        var t = node.translation || [0, 0, 0];
        mesh.position.set(t[0], t[1], t[2]);
        if (node.rotation) mesh.quaternion.set(node.rotation[0], node.rotation[1], node.rotation[2], node.rotation[3]);
        if (node.scale) mesh.scale.set(node.scale[0], node.scale[1], node.scale[2]);
        mesh.name = node.name || "";
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        group.add(mesh);
      });
    });
    return group;
  }

  window.SMR_parseGlb = parseGlb;
  window.SMR_loadGlb = function (url) {
    return fetch(url).then(function (res) {
      if (!res.ok) throw new Error(url);
      return res.arrayBuffer();
    }).then(parseGlb);
  };
})();
