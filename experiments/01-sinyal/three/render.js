import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const width = 480, height = 270, frameCount = 72, fps = 24;
const convert = ([x, y, z]) => new THREE.Vector3(x, z, -y);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x242c43);
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(width, height);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

function spot(name, position, target, color, intensity, shadow = false) {
  const light = new THREE.SpotLight(color, intensity, 20, Math.PI / 3, 0.75, 2);
  light.name = name;
  light.position.copy(convert(position));
  light.target.position.copy(convert(target));
  if (shadow) {
    light.castShadow = true;
    light.shadow.mapSize.set(1024, 1024);
    light.shadow.bias = -0.0005;
    light.shadow.normalBias = 0.025;
  }
  scene.add(light, light.target);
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
  const signal = [...materials].filter(mat => /aqua beacon/i.test(mat.name));
  scene.add(new THREE.HemisphereLight(0x8faee5, 0x424353, 0.85));
  spot('Overhead tungsten', [-0.62, 0.26, 2.88], [-0.3, -0.1, 0.5], 0xffa568, 40, true);
  spot('Moon rim', [-3.6, 2.6, 4.8], [0, 0, 1.2], 0x719bff, 110, true);
  spot('Street bounce', [1, -4, 2.9], [0, 0, 1.4], 0x99bfff, 48);
  spot('Kiosk reflection', [2.4, -1.75, 1.65], [0.6, 0.3, 1.5], 0x75ceb0, 25);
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
    beacon.intensity = frame.signal_energy * 0.4;
    for (const mat of signal) mat.emissiveIntensity = frame.signal_emission;
    renderer.render(scene, camera);
    const png = await new Promise(resolve => renderer.domElement.toBlob(resolve, 'image/png'));
    if (!png) throw new Error(`Frame ${number} capture failed`);
    await post(`/frame/${number}`, png, 'image/png');
  }
  await post('/complete', JSON.stringify({
    engine: `Three.js r${THREE.REVISION}`, hardware, width, height, fps,
    animationClips: gltf.animations.map(clip => ({name: clip.name, duration: clip.duration, tracks: clip.tracks.length})),
    signalMaterials: signal.length, frameLoopSeconds: (performance.now() - start) / 1000,
  }));
}

run().catch(error => post('/error', JSON.stringify({message: error.stack || String(error)})));
