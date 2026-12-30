// Inférence dans le navigateur : même modèle et même prétraitement que plant_ai/model.py.
// Le modèle calcule lui-même x * 2 - 1 : il attend des pixels entre 0 et 1.
"use strict";

const MODEL_URL = "assets/plant_disease_model.tflite";
const TOP_K = 5;
const pourcent = (p) => `${(p * 100).toLocaleString("fr-FR", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} %`;
const SEUIL_CONFIANCE = 0.5;

tflite.setWasmPath("https://cdn.jsdelivr.net/npm/@tensorflow/tfjs-tflite@0.0.1-alpha.10/wasm/");

const $ = (id) => document.getElementById(id);
let model = null;
let data = null;

function titre(c) {
  return `${c.plante} — ${c.saine ? "saine" : c.maladie}`;
}

function etat(texte, erreur = false) {
  $("etat").textContent = texte;
  $("etat").classList.toggle("erreur", erreur);
  $("etat").hidden = !texte;
}

async function init() {
  try {
    const [json, m] = await Promise.all([
      fetch("plant_data.json").then((r) => r.json()),
      tflite.loadTFLiteModel(MODEL_URL),
    ]);
    data = json;
    model = m;
    afficherPlantes();
    etat("Modèle prêt. Choisissez une photo.");
  } catch (e) {
    console.error(e);
    etat("Le modèle n'a pas pu être chargé. Rechargez la page.", true);
  }
}

// Image -> tenseur (1, 224, 224, 3) aux valeurs entre 0 et 1.
function pretraiter(bitmap) {
  const size = data.input_size;
  const ctx = $("canvas").getContext("2d", { willReadFrequently: true });
  ctx.imageSmoothingEnabled = true;
  ctx.imageSmoothingQuality = "high";
  ctx.drawImage(bitmap, 0, 0, size, size);
  const px = ctx.getImageData(0, 0, size, size).data;
  const arr = new Float32Array(size * size * 3);
  for (let i = 0, j = 0; i < px.length; i += 4) {
    arr[j++] = px[i] / 255;
    arr[j++] = px[i + 1] / 255;
    arr[j++] = px[i + 2] / 255;
  }
  return tf.tensor4d(arr, [1, size, size, 3]);
}

async function analyser(blob) {
  if (!model) return;
  etat("Analyse…");
  $("apercu").src = URL.createObjectURL(blob);
  $("apercu").hidden = false;
  $("consigne").hidden = true;

  let bitmap;
  try {
    // imageOrientation : applique l'orientation EXIF, comme ImageOps.exif_transpose.
    bitmap = await createImageBitmap(blob, { imageOrientation: "from-image" });
  } catch {
    etat("Ce fichier n'est pas une image lisible.", true);
    $("resultat").hidden = true;
    return;
  }

  const input = pretraiter(bitmap);
  const output = model.predict(input);
  const probs = Array.from(await output.data());
  input.dispose();
  output.dispose();
  bitmap.close();

  const ordre = probs.map((p, i) => [p, i]).sort((a, b) => b[0] - a[0]).slice(0, TOP_K);
  afficher(ordre);
  window.dernierePrediction = ordre.map(([p, i]) => ({ label: data.classes[i].label, confidence: p }));
}

function afficher(ordre) {
  const [p, i] = ordre[0];
  const c = data.classes[i];
  $("plante").textContent = c.plante;
  $("confiance").textContent = pourcent(p);
  $("badge").textContent = c.saine ? "✅ Feuille saine" : `⚠️ Maladie détectée : ${c.maladie}`;
  $("badge").className = "badge " + (c.saine ? "ok" : "ko");
  $("alerte").hidden = p >= SEUIL_CONFIANCE;
  for (const champ of ["categorie", "ensoleillement", "sol", "arrosage", "entretien"]) {
    $(champ).textContent = c[champ] || "—";
  }

  const liste = $("scores");
  liste.replaceChildren();
  for (const [prob, idx] of ordre) {
    const li = document.createElement("li");
    const nom = document.createElement("span");
    nom.textContent = titre(data.classes[idx]);
    const val = document.createElement("span");
    val.textContent = pourcent(prob);
    const barre = document.createElement("div");
    barre.className = "barre";
    barre.style.setProperty("--p", `${(prob * 100).toFixed(1)}%`);
    li.append(nom, val, barre);
    liste.append(li);
  }

  etat("");
  $("resultat").hidden = false;
}

function depuisInput(e) {
  const f = e.target.files && e.target.files[0];
  if (f) analyser(f);
  e.target.value = "";
}

function afficherPlantes() {
  const groupes = {};                       // { "Tomate": ["Mildiou", "Alternariose", …], … }
  for (const c of data.classes) {
    if (!groupes[c.plante]) groupes[c.plante] = [];
    if (!c.saine) groupes[c.plante].push(c.maladie);
  }
  const noms = Object.keys(groupes).sort((x, y) => x.localeCompare(y, "fr"));
  for (const plante of noms) {
    const maladies = groupes[plante];
    const li = document.createElement("li");
    const nom = document.createElement("strong");
    nom.textContent = plante;
    const detail = maladies.length ? maladies.join(", ") : "feuille saine uniquement";
    li.append(nom, ` : ${detail}`);
    $("plantes").append(li);
  }
}

function recommencer() {
  $("resultat").hidden = true;
  $("apercu").hidden = true;
  $("apercu").removeAttribute("src");
  $("consigne").hidden = false;
  etat("Modèle prêt. Choisissez une photo.");
}

$("recommencer").addEventListener("click", recommencer);
$("fichier").addEventListener("change", depuisInput);
$("camera").addEventListener("change", depuisInput);

const drop = $("drop");
drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("survol"); });
drop.addEventListener("dragleave", () => drop.classList.remove("survol"));
drop.addEventListener("drop", (e) => {
  e.preventDefault();
  drop.classList.remove("survol");
  const f = e.dataTransfer.files && e.dataTransfer.files[0];
  if (f) analyser(f);
});

$("exemples").addEventListener("click", async (e) => {
  const b = e.target.closest("button[data-src]");
  if (!b) return;
  const blob = await fetch(b.dataset.src).then((r) => r.blob());
  analyser(blob);
});

init();
