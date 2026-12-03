const cards = document.querySelector("#cards");
const viewer = document.querySelector("#viewer");
const title = document.querySelector("#viewer-title");
const closeBtn = document.querySelector("#viewer-close");
let renderer;

const models = await fetch("models.json").then((r) => r.json());

for (const model of models) {
  const card = document.createElement("article");
  card.className = "card";
  const img = document.createElement("img");
  img.src = model.render;
  img.alt = `${model.title}: ${model.summary}`;
  const h = document.createElement("h3");
  h.textContent = model.title;
  const formula = document.createElement("p");
  formula.textContent = model.formula;
  const links = document.createElement("div");
  links.className = "links";
  const stl = document.createElement("a");
  stl.href = model.stl;
  stl.textContent = `${model.title} STL`;
  stl.download = "";
  links.append(stl);
  if (model.audio) {
    const audio = document.createElement("a");
    audio.href = model.audio;
    audio.textContent = `${model.title} spoken`;
    links.append(audio);
  }
  if (model.sonify) {
    const tone = document.createElement("a");
    tone.href = model.sonify;
    tone.textContent = `${model.title} tone`;
    links.append(tone);
  }
  const view = document.createElement("button");
  view.type = "button";
  view.textContent = `${model.title} 3D`;
  view.addEventListener("click", () => openViewer(model));
  links.append(view);
  card.append(img, h, formula, links);
  cards.append(card);
}

closeBtn.addEventListener("click", shut);
viewer.addEventListener("click", (event) => {
  if (event.target === viewer) shut();
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") shut();
});

function shut() {
  viewer.classList.remove("open");
  viewer.hidden = true;
  if (renderer) {
    renderer.dispose();
    renderer = null;
  }
}

async function openViewer(model) {
  title.textContent = model.title;
  viewer.hidden = false;
  viewer.classList.add("open");
  closeBtn.focus();
  const canvas = document.querySelector("#view");
  try {
    const THREE = await import("https://unpkg.com/three@0.170.0/build/three.module.js");
    const { STLLoader } = await import("https://unpkg.com/three@0.170.0/examples/jsm/loaders/STLLoader.js");
    const width = canvas.clientWidth || 800;
    const height = canvas.clientHeight || 560;
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setSize(width, height, false);
    renderer.setClearColor(0xf4f0e6);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(35, width / height, 0.1, 2000);
    scene.add(new THREE.AmbientLight(0xffffff, 0.7));
    const key = new THREE.DirectionalLight(0xffffff, 1.1);
    key.position.set(80, -120, 160);
    scene.add(key);
    const geometry = await new STLLoader().loadAsync(model.stl);
    geometry.computeVertexNormals();
    const material = new THREE.MeshStandardMaterial({ color: 0xd9d3c5, roughness: 0.6, metalness: 0 });
    const mesh = new THREE.Mesh(geometry, material);
    geometry.computeBoundingBox();
    const box = geometry.boundingBox;
    const center = box.getCenter(new THREE.Vector3());
    mesh.position.sub(center);
    scene.add(mesh);
    const size = box.getSize(new THREE.Vector3()).length();
    camera.position.set(size * 0.7, -size * 0.9, size * 0.7);
    camera.lookAt(0, 0, 0);
    renderer.render(scene, camera);
    canvas.setAttribute("aria-label", `3D view of ${model.title}. Drag is not enabled in this preview; it is a still of the file.`);
  } catch (error) {
    title.textContent = `${model.title} — 3D view needs a network connection. The still image is on the card.`;
    console.error(error);
  }
}
