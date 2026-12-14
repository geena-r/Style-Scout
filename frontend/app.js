// ---- config -------------------------------------------------------------
const API_BASE = "http://127.0.0.1:5001";
const API_URL = `${API_BASE}/search`;
const USE_MOCK = false;
const MIN_CROP = 24;         // smallest outline
const MAX_UPLOAD_SIDE = 1024; // downscale big crops before uploading

// ---- elements & state ---------------------------------------------------
const $ = (id) => document.getElementById(id);
const dropzone = $("dropzone"), fileInput = $("file"), stage = $("stage");
const canvas = $("canvas"), ctx = canvas.getContext("2d");
const statusEl = $("status"), searchBtn = $("search"), resetBtn = $("reset");
const results = $("results"), grid = $("grid");

let img = null;    // the loaded image
let rect = null;   // current outline {x, y, w, h} in canvas pixels
let anchor = null; // where the drag started

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

function setStatus(msg, isError = false) {
  statusEl.textContent = msg;
  statusEl.classList.toggle("is-error", isError);
}

function updateButton() {
  searchBtn.disabled = !rect;
}

//  load a photo 
fileInput.addEventListener("change", () => loadFile(fileInput.files[0]));

function loadFile(file) {
  if (!file || !file.type.startsWith("image/")) {
    setStatus("That file isn't upported. Choose a JPG, PNG or WebP.", true);
    return;
  }
  const url = URL.createObjectURL(file);
  const im = new Image();
  im.onload = () => {
    URL.revokeObjectURL(url);
    img = im;
    rect = null;
    // Size the canvas to fit the screen while keeping the photo's proportions
    const maxW = Math.min(960, window.innerWidth - 48);
    const maxH = window.innerHeight * 0.7;
    const s = Math.min(maxW / im.naturalWidth, maxH / im.naturalHeight, 1);
    canvas.width = Math.round(im.naturalWidth * s);
    canvas.height = Math.round(im.naturalHeight * s);
    dropzone.hidden = true;
    stage.hidden = false;
    resetBtn.hidden = false;
    results.hidden = true;
    draw();
    updateButton();
    setStatus("Drag over the top to outline it.");
  };
  im.onerror = () => setStatus("We couldn't read that image. Try again or try a different image!", true);
  im.src = url;
}

resetBtn.addEventListener("click", () => {
  img = null; rect = null; anchor = null;
  fileInput.value = "";
  stage.hidden = true;
  results.hidden = true;
  resetBtn.hidden = true;
  dropzone.hidden = false;
  updateButton();
  setStatus("");
});

//  Drawing the outline 
function draw() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
  if (!rect) return;
  const { x, y, w, h } = rect;

  // Dim everything outside the outline
  ctx.fillStyle = "rgba(34, 25, 46, 0.55)";
  ctx.beginPath();
  ctx.rect(0, 0, canvas.width, canvas.height);
  ctx.rect(x, y, w, h);
  ctx.fill("evenodd");

  // Thin frame plus heavier corner ticks
  ctx.strokeStyle = "#fff";
  ctx.lineWidth = 1;
  ctx.strokeRect(x, y, w, h);
  const t = Math.min(18, w / 3, h / 3);
  ctx.lineWidth = 4;
  ctx.beginPath();
  [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]].forEach(([cx, cy, dx, dy]) => {
    ctx.moveTo(cx + dx * t, cy);
    ctx.lineTo(cx, cy);
    ctx.lineTo(cx, cy + dy * t);
  });
  ctx.stroke();
}

// convert a pointer position to canvas pixels
function pointerPos(e) {
  const r = canvas.getBoundingClientRect();
  return {
    x: clamp((e.clientX - r.left) * (canvas.width / r.width), 0, canvas.width),
    y: clamp((e.clientY - r.top) * (canvas.height / r.height), 0, canvas.height),
  };
}

canvas.addEventListener("pointerdown", (e) => {
  anchor = pointerPos(e);
  rect = null;
  canvas.setPointerCapture(e.pointerId);
  updateButton();
});

canvas.addEventListener("pointermove", (e) => {
  if (!anchor) return;
  const p = pointerPos(e);
  // min/abs so you can drag in any direction
  rect = {
    x: Math.min(anchor.x, p.x), y: Math.min(anchor.y, p.y),
    w: Math.abs(p.x - anchor.x), h: Math.abs(p.y - anchor.y),
  };
  draw();
});

function endDrag() {
  if (!anchor) return;
  anchor = null;
  if (rect && (rect.w < MIN_CROP || rect.h < MIN_CROP)) {
    rect = null;
    draw();
    setStatus("Pleae drag a larger area around the top!", true);
  } else if (rect) {
    setStatus("Looks good! Find similar tops or drag again to adjust.");
  }
  updateButton();
}
canvas.addEventListener("pointerup", endDrag);
canvas.addEventListener("pointercancel", endDrag);

// Crop & send 
function cropToBlob() {
  const k = img.naturalWidth / canvas.width; // canvas px -> original photo px
  const sw = rect.w * k, sh = rect.h * k;
  const down = Math.min(1, MAX_UPLOAD_SIDE / Math.max(sw, sh));
  const out = document.createElement("canvas");
  out.width = Math.round(sw * down);
  out.height = Math.round(sh * down);
  out.getContext("2d").drawImage(img, rect.x * k, rect.y * k, sw, sh, 0, 0, out.width, out.height);
  return new Promise((resolve) => out.toBlob(resolve, "image/jpeg", 0.92));
}

async function postSearch(blob) {
  const body = new FormData();
  body.append("image", blob, "crop.jpg");
  const res = await fetch(API_URL, { method: "POST", body });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `Server responded with ${res.status}`);
  return data;
}

// *****Fake data for now****
const swatch = (color) =>
  "data:image/svg+xml," + encodeURIComponent(
    `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 300 400'><rect width='300' height='400' fill='#F6F3F7'/>` +
    `<path d='M100 70l-70 50 25 45 35-20v165h120V145l35 20 25-45-70-50q-20 25-50 25t-50-25z' fill='${color}'/></svg>`);

async function mockSearch() {
  await new Promise((r) => setTimeout(r, 700));
  const rows = [
    ["Strap top", 7.99, "#22192E", 0.94], ["Ribbed tank", 9.99, "#C8244F", 0.91],
    ["Jersey top", 12.5, "#8E7CA8", 0.88], ["Cropped tee", 14.99, "#D9A5B3", 0.85],
    ["Linen blend top", null, "#5E6B5A", 0.82],
  ];
  return { results: rows.map(([title, price, color, score], i) => ({
    article_id: 1000 + i, title, price, image_url: swatch(color), similarity_score: score })) };
}

searchBtn.addEventListener("click", async () => {
  if (!rect) return;
  searchBtn.disabled = true;
  searchBtn.textContent = "Searching…";
  setStatus("Looking through our catalog…");
  try {
    const blob = await cropToBlob();
    const data = USE_MOCK ? await mockSearch() : await postSearch(blob);
    renderResults(data.results || []);
  } catch (err) {
    console.error(err);
    setStatus(err instanceof TypeError
      ? "We couldn't reach the search. Please check that the server is running and try again!"
      : err.message, true);
} finally {
    searchBtn.textContent = "Find similar tops";
    updateButton();
  }
});

// Results 
function renderResults(items) {
  grid.replaceChildren();
  if (!items.length) {
    results.hidden = true;
    setStatus("No close matches. Try outlining just the garment with no background", true);
    return;
  }
  items.forEach((it) => {
    const li = document.createElement("li");
    li.className = "item";

    const pic = document.createElement("img");
    pic.src = /^(https?:|data:)/.test(it.image_url) ? it.image_url : API_BASE + it.image_url;
    pic.alt = it.title;
    pic.loading = "lazy";
    pic.onerror = () => { pic.onerror = null; pic.src = swatch("#E4DDE8"); };

    const h3 = document.createElement("h3");
    h3.textContent = it.title; // textContent

    const meta = document.createElement("div");
    meta.className = "meta";
    const price = document.createElement("span");
    price.className = "price";
    const n = Number(it.price);
    price.textContent = it.price != null && Number.isFinite(n) ? `$${n.toFixed(2)}` : "Price unavailable.";
    const match = document.createElement("span");
    match.className = "match";
    match.textContent = `${Math.round(clamp(it.similarity_score, 0, 1) * 100)}% match`;
    meta.append(price, match);

    li.append(pic, h3, meta);
    grid.append(li);
  });
  results.hidden = false;
  setStatus("Here's what we found!");
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  results.scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "start" });
}
