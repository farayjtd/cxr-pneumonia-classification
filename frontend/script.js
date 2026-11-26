/* CXR Pneumonia Comparison Demo — progressive analysis.
   Receives real NDJSON events from FastAPI: resize, AHS, then S1–S4
   predictions and Grad-CAM one by one. No artificial animation/timers.
*/
'use strict';

const $ = selector => document.querySelector(selector);
const input = $('#file-input');
const dropzone = $('#dropzone');
const uploadPreview = $('#image-preview');
const emptyPreview = $('#empty-preview');
const fileName = $('#file-name');
const clearButton = $('#clear-button');
const analyzeButton = $('#analyze-button');
const status = $('#status');
const resultsLabel = $('#results-label');
const pipelineStatus = $('#pipeline-status');
const scenarios = ['S1', 'S2', 'S3', 'S4'];
const maxBytes = 10 * 1024 * 1024;
const validTypes = new Set(['image/jpeg', 'image/png', 'image/webp']);
const apiBase = String(window.CXR_CONFIG?.API_BASE || '').trim().replace(/\/$/, '');
const apiEndpoint = `${apiBase}/api/analyze-stream`;
const percent = new Intl.NumberFormat('id-ID', {
  minimumFractionDigits: 2, maximumFractionDigits: 2,
});

let selectedFile = null;
let objectUrl = null;
let currentController = null;

function notify(message, error = false) {
  status.textContent = message;
  status.classList.toggle('is-error', error);
}
function putImage(selector, src, alt = '') {
  const img = $(selector);
  img.src = src;
  if (alt) img.alt = alt;
  img.hidden = false;
}
function clearImage(selector) {
  const img = $(selector);
  img.hidden = true;
  img.removeAttribute('src');
}
function setStage(stage, src = null) {
  const mapping = {
    resized: ['#pipeline-resized', '#resized-empty'],
    s1: ['#branch-s1', '#branch-s1-empty'],
    ahs: ['#branch-ahs', '#branch-ahs-empty'],
  };
  const [imageSelector, emptySelector] = mapping[stage];
  if (src) {
    putImage(imageSelector, src);
    $(emptySelector).hidden = true;
    $(imageSelector).closest('.stage-image-box').classList.add('is-ready');
  } else {
    clearImage(imageSelector);
    $(emptySelector).hidden = false;
    $(imageSelector).closest('.stage-image-box').classList.remove('is-ready');
  }
}
function setCardMessage(key, message) {
  const card = $(`[data-scenario="${key}"]`);
  const slot = card.querySelector('.result-image');
  const placeholder = document.createElement('span');
  placeholder.className = 'placeholder-message';
  placeholder.textContent = message;
  slot.replaceChildren(placeholder);
  card.classList.remove('is-complete');
}
function resetResults() {
  resultsLabel.textContent = 'Menunggu analisis';
  pipelineStatus.textContent = selectedFile ? 'Citra dipilih' : 'Menunggu citra';
  for (const key of scenarios) {
    const card = $(`[data-scenario="${key}"]`);
    setCardMessage(key, 'Menunggu giliran analisis');
    card.querySelector('.model-image-slot').replaceChildren();
    card.querySelector('.input-details').open = false;
    card.querySelector('[data-result="prediction"]').textContent = '—';
    card.querySelector('[data-result="prediction"]').classList.remove('is-normal', 'is-pneumonia');
    card.querySelector('[data-result="confidence-score"]').textContent = '—';
  }
  setStage('resized');
  setStage('s1');
  setStage('ahs');
}
function stopCurrentRequest() {
  if (currentController) {
    currentController.abort();
    currentController = null;
  }
  analyzeButton.textContent = 'Analisis empat skenario ↗';
  analyzeButton.removeAttribute('aria-busy');
  analyzeButton.disabled = !selectedFile;
}
function clearFile() {
  stopCurrentRequest();
  selectedFile = null;
  input.value = '';
  clearImage('#image-preview');
  clearImage('#pipeline-original');
  emptyPreview.hidden = false;
  $('#original-empty').hidden = false;
  $('#original-dimensions').textContent = 'Resolusi asli: —';
  fileName.textContent = 'Belum ada file yang dipilih';
  clearButton.hidden = true;
  analyzeButton.disabled = true;
  resetResults();
  notify('Pilih citra untuk memulai analisis.');
  if (objectUrl) URL.revokeObjectURL(objectUrl);
  objectUrl = null;
}
function chooseFile(file) {
  if (!file) return;
  if (!validTypes.has(file.type)) {
    notify('Format file tidak didukung. Pilih JPG, PNG, atau WEBP.', true);
    return;
  }
  if (!file.size || file.size > maxBytes) {
    notify('Ukuran gambar harus lebih dari 0 dan tidak melebihi 10 MB.', true);
    return;
  }
  stopCurrentRequest();
  selectedFile = file;
  if (objectUrl) URL.revokeObjectURL(objectUrl);
  objectUrl = URL.createObjectURL(file);
  putImage('#image-preview', objectUrl);
  putImage('#pipeline-original', objectUrl);
  emptyPreview.hidden = true;
  $('#original-empty').hidden = true;
  $('#original-dimensions').textContent = 'Resolusi asli: memuat...';
  uploadPreview.onload = () => {
    if (selectedFile === file) {
      $('#original-dimensions').textContent =
        `Resolusi asli: ${uploadPreview.naturalWidth} × ${uploadPreview.naturalHeight} piksel`;
    }
  };
  uploadPreview.onerror = () => {
    if (selectedFile === file) notify('Pratinjau gambar gagal dibuka.', true);
  };
  fileName.textContent = file.name;
  clearButton.hidden = false;
  analyzeButton.disabled = false;
  resetResults();
  notify('Citra siap. Klik “Analisis empat skenario” untuk memulai.');
}
function addResultImage(container, src, alt) {
  const img = document.createElement('img');
  img.src = src;
  img.alt = alt;
  img.decoding = 'async';
  container.replaceChildren(img);
}
function isPngDataUrl(s) {
  return typeof s === 'string' && s.startsWith('data:image/png;base64,');
}
function renderModel(key, result) {
  if (!scenarios.includes(key) || !result ||
      !isPngDataUrl(result.gradcam_image) || !isPngDataUrl(result.input_image) ||
      !Number.isFinite(Number(result.pneumonia_probability_percent)) ||
      typeof result.prediction !== 'string') {
    throw new Error('Format hasil model tidak sesuai.');
  }
  const card = $(`[data-scenario="${key}"]`);
  addResultImage(card.querySelector('.result-image'), result.gradcam_image,
    `Grad-CAM ${key}, ditampilkan utuh tanpa pemotongan`);
  addResultImage(card.querySelector('.model-image-slot'), result.input_image,
    `Input model ${key} sebelum overlay Grad-CAM`);
  const pneumoniaScore = Number(result.pneumonia_probability_percent);
  if (pneumoniaScore < 0 || pneumoniaScore > 100 ||
      !['Normal', 'Pneumonia'].includes(result.prediction)) {
    throw new Error('Nilai prediksi model tidak valid.');
  }
  const confidenceScore = result.prediction === 'Normal' ? 100 - pneumoniaScore : pneumoniaScore;
  const predictionBadge = card.querySelector('[data-result="prediction"]');
  predictionBadge.textContent = result.prediction;
  predictionBadge.classList.remove('is-normal', 'is-pneumonia');
  predictionBadge.classList.add(result.prediction === 'Normal' ? 'is-normal' : 'is-pneumonia');
  card.querySelector('[data-result="confidence-score"]').textContent =
    `${percent.format(confidenceScore)}%`;
  card.classList.add('is-complete');
}

async function analyze() {
  if (!selectedFile || currentController) return;
  if (location.protocol === 'file:') {
    notify('Buka web dari http://127.0.0.1:8000/demo/ agar terhubung ke API.', true);
    return;
  }
  const controller = new AbortController();
  currentController = controller;
  resetResults();
  analyzeButton.disabled = true;
  analyzeButton.textContent = 'Analisis berlangsung...';
  analyzeButton.setAttribute('aria-busy', 'true');
  pipelineStatus.textContent = 'Menyiapkan citra...';
  resultsLabel.textContent = 'Menunggu model';
  notify('Memproses citra: tahap resize akan ditampilkan lebih dulu.');
  // Jump to the section in which each stage appears, avoiding an empty wait.
  $('#pipeline-title').scrollIntoView({ behavior: 'smooth', block: 'start' });

  const body = new FormData();
  body.append('file', selectedFile, selectedFile.name);
  let completeCount = 0;
  let streamComplete = false;

  function processEvent(event) {
    if (currentController !== controller) return;
    switch (event.type) {
      case 'resize':
        if (!isPngDataUrl(event.image)) throw new Error('Gambar resize tidak valid.');
        setStage('resized', event.image);
        setStage('s1', event.image);
        pipelineStatus.textContent = 'Resize selesai';
        notify('Tahap 1/3 selesai: hasil resize 224 × 224 telah muncul.');
        break;
      case 'ahs':
        if (!isPngDataUrl(event.image)) throw new Error('Gambar AHS tidak valid.');
        setStage('ahs', event.image);
        pipelineStatus.textContent = 'AHS selesai';
        notify('Tahap 2/3 selesai: hasil AHS muncul. Menghitung Grad-CAM per skenario...');
        break;
      case 'model_start':
        if (!scenarios.includes(event.scenario)) throw new Error('Skenario tidak dikenali.');
        setCardMessage(event.scenario, `Menghitung Grad-CAM ${event.scenario}...`);
        resultsLabel.textContent = `Memproses ${event.scenario}`;
        pipelineStatus.textContent = `Grad-CAM ${event.scenario}`;
        notify(`Sedang menjalankan ${event.scenario} (${completeCount} dari 4 selesai).`);
        break;
      case 'model_result':
        renderModel(event.scenario, event.result);
        completeCount += 1;
        resultsLabel.textContent = `${completeCount} dari 4 model selesai`;
        notify(`Grad-CAM ${event.scenario} siap. ${completeCount} dari 4 skenario selesai.`);
        break;
      case 'complete':
        if (completeCount !== 4) throw new Error('Hasil model belum lengkap.');
        streamComplete = true;
        pipelineStatus.textContent = 'Semua tahap selesai';
        resultsLabel.textContent = 'Analisis selesai';
        notify('Selesai. Resize, AHS, dan Grad-CAM S1–S4 telah ditampilkan bertahap.');
        break;
      case 'error':
        throw new Error(String(event.detail || 'Proses analisis backend gagal.'));
      default:
        throw new Error('Tahap analisis tidak dikenali.');
    }
  }

  try {
    const response = await fetch(apiEndpoint, { method: 'POST', body, signal: controller.signal });
    if (!response.ok) {
      const info = await response.json().catch(() => null);
      throw new Error(typeof info?.detail === 'string' ? info.detail : `HTTP ${response.status}`);
    }
    if (!response.body) throw new Error('Browser tidak mendukung pembacaan hasil bertahap.');
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let remainder = '';
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      remainder += decoder.decode(value, { stream: true });
      let newline;
      while ((newline = remainder.indexOf('\n')) !== -1) {
        const line = remainder.slice(0, newline).trim();
        remainder = remainder.slice(newline + 1);
        if (line) processEvent(JSON.parse(line));
      }
    }
    remainder += decoder.decode();
    if (remainder.trim()) processEvent(JSON.parse(remainder.trim()));
    if (!streamComplete) throw new Error('Koneksi terputus sebelum seluruh model selesai.');
  } catch (error) {
    if (!controller.signal.aborted) {
      pipelineStatus.textContent = `Terhenti pada ${completeCount} model`;
      resultsLabel.textContent = `${completeCount} dari 4 selesai`;
      // Keep successful partial stages and cards visible for debugging.
      notify(`Analisis belum selesai: ${error.message}`, true);
    }
  } finally {
    if (currentController === controller) {
      currentController = null;
      analyzeButton.disabled = !selectedFile;
      analyzeButton.textContent = 'Analisis empat skenario ↗';
      analyzeButton.removeAttribute('aria-busy');
    }
  }
}

input.addEventListener('change', () => chooseFile(input.files?.[0]));
dropzone.addEventListener('click', () => input.click());
dropzone.addEventListener('keydown', event => {
  if (event.key === 'Enter' || event.key === ' ') {
    event.preventDefault();
    input.click();
  }
});
for (const type of ['dragenter', 'dragover']) {
  dropzone.addEventListener(type, event => {
    event.preventDefault();
    dropzone.classList.add('drag-over');
  });
}
for (const type of ['dragleave', 'drop']) {
  dropzone.addEventListener(type, event => {
    event.preventDefault();
    dropzone.classList.remove('drag-over');
  });
}
dropzone.addEventListener('drop', event => {
  event.preventDefault();
  dropzone.classList.remove('drag-over');
  chooseFile(event.dataTransfer?.files?.[0]);
});
clearButton.addEventListener('click', clearFile);
analyzeButton.addEventListener('click', analyze);
resetResults();
