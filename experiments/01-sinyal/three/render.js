import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const width = 480, height = 270, frameCount = 72, fps = 24;
const convert = ([x, y, z]) => new THREE.Vector3(x, z, -y);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x222a3b);
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(width, height);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
document.body.appendChild(renderer.domElement);

function spot(name, position, target, color, intensity, shadow = false) {
  const light = new THREE.SpotLight(color, intensity, 20, Math.PI / 3, 0.75, 2);
  light.name = name;
  light.position.copy(convert(position));
  light.target.position.copy(convert(target));
  if (shadow) {
    light.castShadow = true;
    light.shadow.mapSize.set(1024, 1024);
    light.shadow.radius = 5;
    light.shadow.intensity = 0.72;
    light.shadow.bias = -0.0005;
    light.shadow.normalBias = 0.015;
  }
  scene.add(light, light.target);
}

// The Blender noise/bump nodes cannot travel in glTF. Approximate the original
// material grain in object space, with a scale independent of mesh transforms.
const grainStrength = new Map([
  ['Wet speckled basalt', 0.28], ['Ceramic green enamel', 0.18],
  ['Night concrete', 0.25], ['Ocher markings', 0.15],
  ['Vermilion rain shell', 0.22], ['Storm-blue woven fabric', 0.16],
]);

function restoreGrain(material) {
  const strength = grainStrength.get(material.name);
  if (!strength || !material.isMeshStandardMaterial) return;
  material.onBeforeCompile = shader => {
    shader.uniforms.grainStrength = { value: strength };
    shader.vertexShader = `varying vec3 vGrainPosition;\n${shader.vertexShader}`
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vGrainPosition = position * vec3(length(modelMatrix[0].xyz),
          length(modelMatrix[1].xyz), length(modelMatrix[2].xyz));`);
    shader.fragmentShader = `
      varying vec3 vGrainPosition;
      uniform float grainStrength;
      float grainHash(vec3 p) {
        p = fract(p * 0.3183099 + vec3(0.11, 0.31, 0.73));
        p *= 17.0;
        return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
      }
      float grainNoise(vec3 p) {
        vec3 i = floor(p), f = fract(p);
        f = f * f * (3.0 - 2.0 * f);
        return mix(mix(mix(grainHash(i), grainHash(i + vec3(1,0,0)), f.x),
          mix(grainHash(i + vec3(0,1,0)), grainHash(i + vec3(1,1,0)), f.x), f.y),
          mix(mix(grainHash(i + vec3(0,0,1)), grainHash(i + vec3(1,0,1)), f.x),
          mix(grainHash(i + vec3(0,1,1)), grainHash(i + vec3(1,1,1)), f.x), f.y), f.z);
      }
      ${shader.fragmentShader}`
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec3 grainCoord = vGrainPosition * 27.0;
        float grainFilter = 1.0 - smoothstep(0.45, 1.35, length(fwidth(grainCoord)));
        float grain = grainNoise(grainCoord) - 0.5;
        diffuseColor.rgb *= 1.0 + grain * grainFilter * grainStrength * 0.45;`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        vec3 grainDx = dFdx(-vViewPosition);
        vec3 grainDy = dFdy(-vViewPosition);
        vec3 grainR1 = cross(grainDy, normal), grainR2 = cross(normal, grainDx);
        float grainDet = dot(grainDx, grainR1) * faceDirection;
        float grainHeight = grain * grainStrength * 0.009;
        vec3 grainGradient = sign(grainDet) * (dFdx(grainHeight)*grainR1 + dFdy(grainHeight)*grainR2);
        normal = normalize(max(abs(grainDet), 1e-9) * normal - grainGradient * grainFilter);`);
  };
}

async function post(path, body, type = 'application/json') {
  const response = await fetch(path, { method: 'POST', body, headers: { 'Content-Type': type } });
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
}

async function run() {
  const gltf = await new GLTFLoader().loadAsync('/sinyal.glb');
  const metadata = await (await fetch('/sinyal.json')).json();
  if (metadata.fps !== fps || metadata.frames.length !== frameCount) throw new Error('Unexpected frame metadata');
  scene.add(gltf.scene);
  const camera = gltf.cameras[0];
  if (!camera) throw new Error('Exported GLB has no camera');
  if (!gltf.animations.length) throw new Error('Exported GLB has no animation');
  const materials = new Set();
  const existingLights = [];
  gltf.scene.traverse(object => {
    if (object.isLight) existingLights.push(object);
    if (object.isMesh) {
      object.castShadow = !object.name.toLowerCase().includes('rain');
      object.receiveShadow = true;
      for (const material of Array.isArray(object.material) ? object.material : [object.material]) {
        materials.add(material);
        if (object.name.toLowerCase().includes('rain')) material.side = THREE.DoubleSide;
      }
    }
  });
  existingLights.forEach(light => light.removeFromParent());
  materials.forEach(restoreGrain);
  const signal = [...materials].filter(mat => /aqua beacon/i.test(mat.name));
  scene.add(new THREE.HemisphereLight(0x99b5de, 0x69616a, 1.15));
  spot('Overhead tungsten', [-0.62, 0.26, 2.88], [-0.3, -0.1, 0.5], 0xffbc8e, 56, true);
  spot('Moon rim', [-3.6, 2.6, 4.8], [0, 0, 1.2], 0x87abeb, 85, true);
  spot('Street bounce', [1, -4, 2.9], [0, 0, 1.4], 0xa6c8ef, 58);
  spot('Kiosk reflection', [2.4, -1.75, 1.65], [0.6, 0.3, 1.5], 0x85d7c4, 20);
  const beacon = new THREE.PointLight(0x71ffbc, 0, 3, 2);
  beacon.position.copy(convert([0.77, -0.30, 1.66]));
  scene.add(beacon);
  const mixer = new THREE.AnimationMixer(gltf.scene);
  for (const clip of gltf.animations) {
    const action = mixer.clipAction(clip);
    action.setLoop(THREE.LoopOnce, 1);
    action.clampWhenFinished = true;
    action.play();
  }
  camera.aspect = width / height;
  const context = renderer.getContext();
  const debug = context.getExtension('WEBGL_debug_renderer_info');
  const hardware = debug ? context.getParameter(debug.UNMASKED_RENDERER_WEBGL) : context.getParameter(context.RENDERER);
  const start = performance.now();
  for (let number = 1; number <= frameCount; number++) {
    mixer.setTime((number - 1) / fps);
    const frame = metadata.frames[number - 1];
    camera.fov = THREE.MathUtils.radToDeg(frame.camera_fov_y);
    camera.updateProjectionMatrix();
    beacon.intensity = frame.signal_energy * 0.08;
    for (const mat of signal) mat.emissiveIntensity = Math.min(0.9, frame.signal_emission * 0.32);
    renderer.render(scene, camera);
    const png = await new Promise(resolve => renderer.domElement.toBlob(resolve, 'image/png'));
    if (!png) throw new Error(`Frame ${number} capture failed`);
    await post(`/frame/${number}`, png, 'image/png');
  }
  await post('/complete', JSON.stringify({
    engine: `Three.js r${THREE.REVISION}`, hardware, width, height, fps,
    animationClips: gltf.animations.map(clip => ({name: clip.name, duration: clip.duration, tracks: clip.tracks.length})),
    signalMaterials: signal.length, grainMaterials: [...materials].filter(mat => grainStrength.has(mat.name)).length,
    quality: 'soft PCF shadows, restrained beacon, procedural grain', frameLoopSeconds: (performance.now() - start) / 1000,
  }));
}

run().catch(error => post('/error', JSON.stringify({message: error.stack || String(error)})));
