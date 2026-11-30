"""Desktop-only gallery and friendly copy for the existing CXR frontend.

The source files inside frontend/ are never modified. A rendered copy of the
HTML receives desktop presentation and interaction layers at GET /demo/.
"""

from __future__ import annotations


_DESKTOP_STYLE = r"""
/* CSS ONLY for the desktop runtime. No change to the website's stylesheet. */
html.desktop-mode .site-header{height:76px}
html.desktop-mode .hero{padding:26px 4px 25px}
html.desktop-mode .hero h1{font-size:clamp(29px,3.05vw,43px)}
html.desktop-mode .hero-lead{margin-top:11px;max-width:720px}
html.desktop-mode .overview-panel{gap:15px}
html.desktop-mode .quick-guide{padding:15px}
html.desktop-mode #dropzone{cursor:pointer}
html.desktop-mode .empty-upload .desktop-example-hint{
  display:block;max-width:370px;margin:14px auto 11px;
  padding:12px 18px;border:1px solid #bddfdf;border-radius:10px;
  background:#e8f6f5;color:#236772;font-size:12px;line-height:1.6;
}
html.desktop-mode .empty-upload .desktop-example-hint strong{
  display:block;color:#08737b;font-size:13px;margin-top:2px;
}
html.desktop-mode #dropzone:hover .desktop-example-hint,
html.desktop-mode #dropzone:focus-visible .desktop-example-hint{background:#dbf0ee;border-color:#76b9b8}
html.desktop-mode .desktop-sample-modal{
  border:1px solid #d2e4e8;background:#fff;border-radius:20px;padding:0;
  width:min(790px,calc(100vw - 42px));max-height:min(840px,calc(100vh - 35px));
  box-shadow:0 24px 88px rgba(21,49,70,.25);color:#183343;
}
html.desktop-mode .desktop-sample-modal::backdrop{background:rgba(12,37,55,.55);backdrop-filter:blur(3px)}
html.desktop-mode .desktop-modal-header{padding:22px 25px 15px;display:flex;align-items:flex-start;justify-content:space-between;gap:20px}
html.desktop-mode .desktop-modal-header p{margin:0 0 5px;color:#157d86;font-size:10px;font-weight:850;letter-spacing:1.4px}
html.desktop-mode .desktop-modal-header h2{margin:0;font-size:23px;line-height:1.25;letter-spacing:-.45px}
html.desktop-mode .desktop-modal-close{background:#f1f6f8;border:1px solid #dbe8eb;color:#4f6977;border-radius:10px;width:36px;height:36px;font-size:23px;line-height:1}
html.desktop-mode .desktop-modal-close:hover{background:#e2eff1}
html.desktop-mode .desktop-modal-intro{padding:0 25px 15px;color:#617c88;margin:0;font-size:12px;line-height:1.7}
html.desktop-mode .desktop-modal-tabs{padding:0 25px;display:flex;gap:9px;border-bottom:1px solid #e3eded}
html.desktop-mode .desktop-modal-tab{
  border:1px solid #e0ebed;border-radius:11px 11px 0 0;background:#f5f9f9;
  padding:11px 24px;color:#54717e;font-weight:750;font-size:12px;cursor:pointer;
  border-bottom:3px solid transparent;
}
html.desktop-mode .desktop-modal-tab[aria-selected="true"]{
  background:#e5f5f2;color:#0a717b;border-color:#b8dcd8;border-bottom-color:#11747e;
}
html.desktop-mode .desktop-modal-content{padding:18px 25px 8px;max-height:345px;overflow:auto}
html.desktop-mode .desktop-gallery{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:13px}
html.desktop-mode .desktop-gallery-item{
  border:1px solid #dbe9ed;background:#fff;border-radius:13px;padding:7px;
  text-align:left;min-width:0;transition:border-color .15s,box-shadow .15s;
}
html.desktop-mode .desktop-gallery-item:hover,
html.desktop-mode .desktop-gallery-item:focus-visible{
  border-color:#3a9ca1;box-shadow:0 4px 14px rgba(23,91,100,.14);outline:none;
}
html.desktop-mode .desktop-gallery-image{width:100%;aspect-ratio:3/4;display:grid;place-items:center;overflow:hidden;background:#f0f5f6;border-radius:9px}
html.desktop-mode .desktop-gallery-image img{width:100%;height:100%;object-fit:contain;display:block}
html.desktop-mode .desktop-gallery-item strong{display:block;font-size:11px;color:#355668;margin:9px 4px 5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
html.desktop-mode .desktop-gallery-item small{display:block;color:#698995;margin:0 4px 3px;font-size:10px}
html.desktop-mode .desktop-gallery-empty{grid-column:1/-1;text-align:center;border:1px dashed #c4dfe1;padding:28px;border-radius:13px;color:#627d87;font-size:12px;line-height:1.7}
html.desktop-mode .desktop-modal-bottom{margin:11px 25px 24px;padding:15px;background:#f4f9f9;border:1px dashed #b4d7d9;border-radius:13px;text-align:center}
html.desktop-mode .desktop-modal-bottom.drag-over{background:#e5f7f2;border-color:#0e8b82;outline:2px solid #67bcb8}
html.desktop-mode .desktop-modal-bottom strong{font-size:12px;display:block;color:#385c67}
html.desktop-mode .desktop-modal-bottom p{color:#6e8a92;margin:5px 0 11px;font-size:11px}
html.desktop-mode .desktop-own-image{border:1px solid #bddcde;background:#fff;color:#176b76;border-radius:9px;padding:10px 17px;font-weight:750;font-size:12px}
html.desktop-mode .desktop-own-image:hover{background:#e6f3f2}
html.desktop-mode .desktop-modal-note{margin:0 25px 20px;color:#81949c;font-size:10px;line-height:1.5}
html.desktop-mode .results-header .section-subtitle{display:none}
@media(max-width:750px){
 html.desktop-mode .desktop-gallery{grid-template-columns:repeat(2,minmax(0,1fr))}
 html.desktop-mode .desktop-modal-header{padding:19px 17px 12px}
 html.desktop-mode .desktop-modal-intro{padding:0 17px 13px}
 html.desktop-mode .desktop-modal-tabs{padding:0 17px}
 html.desktop-mode .desktop-modal-content{padding:15px 17px 5px}
 html.desktop-mode .desktop-modal-bottom{margin:11px 17px 16px}
 html.desktop-mode .desktop-modal-note{margin:0 17px 17px}
}
"""

_DESKTOP_SCRIPT = r"""
(() => {
  'use strict';
  const modal = document.getElementById('desktop-sample-modal');
  const picker = document.getElementById('file-input');
  const gallery = document.getElementById('desktop-gallery');
  const tabs = Array.from(document.querySelectorAll('.desktop-modal-tab'));
  const dropArea = document.getElementById('desktop-modal-drop');
  const closeButton = document.getElementById('desktop-modal-close');
  const ownButton = document.getElementById('desktop-own-file');
  let samples = { normal: [], pneumonia: [] };
  let currentTab = 'normal';
  let initialized = false;

  function openPicker() {
    if (typeof modal.showModal === 'function' && !modal.open) modal.showModal();
    tabs[0]?.focus();
    if (!initialized) {
      initialized = true;
      fetch('/desktop-api/samples', {cache: 'no-store'})
        .then(r => { if (!r.ok) throw Error('Gagal membaca contoh gambar.'); return r.json(); })
        .then(result => {
          samples = {normal: Array.isArray(result.normal) ? result.normal : [],
                     pneumonia: Array.isArray(result.pneumonia) ? result.pneumonia : []};
          renderGallery();
        })
        .catch(() => {
          gallery.replaceChildren(emptyMessage('Contoh gambar belum tersedia. Tetap bisa memilih gambar dari komputer.'));
        });
    } else renderGallery();
  }
  function closePicker() { if (modal.open) modal.close(); }
  function emptyMessage(message) {
    const node = document.createElement('div');
    node.className = 'desktop-gallery-empty';
    node.textContent = message;
    return node;
  }
  function setTab(kind) {
    if (!['normal','pneumonia'].includes(kind)) return;
    currentTab = kind;
    for (const tab of tabs) {
      const active = tab.dataset.tab === kind;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
    }
    renderGallery();
  }
  function renderGallery() {
    gallery.replaceChildren();
    const items = (samples[currentTab] || []).slice(0, 4);
    if (!items.length) {
      gallery.append(emptyMessage('Belum ada gambar contoh untuk kategori ini. Pilih gambar dari komputer di bawah.'));
      return;
    }
    for (const sample of items) {
      const card = document.createElement('button');
      card.type = 'button';
      card.className = 'desktop-gallery-item';
      card.draggable = true;
      card.title = 'Klik untuk memakai contoh ini';
      const frame = document.createElement('span');
      frame.className = 'desktop-gallery-image';
      const img = document.createElement('img');
      img.src = sample.url;
      img.alt = sample.title;
      img.loading = 'lazy';
      frame.append(img);
      const title = document.createElement('strong');
      title.textContent = sample.title;
      const hint = document.createElement('small');
      hint.textContent = 'Klik untuk memilih';
      card.append(frame,title,hint);
      card.addEventListener('click', () => useSample(sample));
      card.addEventListener('dragstart', event => {
        event.dataTransfer?.setData('application/x-cxr-desktop-sample', sample.url);
        event.dataTransfer?.setData('text/plain', sample.title);
        if (event.dataTransfer) event.dataTransfer.effectAllowed = 'copy';
      });
      gallery.append(card);
    }
  }
  async function useSample(sample) {
    try {
      const response = await fetch(sample.url, {cache:'no-store'});
      if (!response.ok) throw Error('Tidak dapat membuka gambar contoh.');
      const blob = await response.blob();
      const file = new File([blob], sample.filename, {type:'image/png'});
      if (typeof window.chooseFile !== 'function') throw Error('Fitur pemilihan citra belum siap.');
      window.chooseFile(file);
      closePicker();
      document.querySelector('.upload-panel')?.scrollIntoView({behavior:'smooth',block:'start'});
    } catch (error) {
      gallery.replaceChildren(emptyMessage(error.message));
    }
  }
  function chooseOwn() { closePicker(); picker?.click(); }

  closeButton?.addEventListener('click', closePicker);
  ownButton?.addEventListener('click', chooseOwn);
  tabs.forEach(tab => tab.addEventListener('click', () => setTab(tab.dataset.tab)));
  modal?.addEventListener('click', event => {
    if (event.target === modal) closePicker();
  });

  // Capture clicks/keys on the original dropzone before frontend/script.js.
  // Dropping files remains handled by the original frontend JS without changes.
  document.addEventListener('click', event => {
    if (event.target.closest?.('#dropzone')) {
      event.preventDefault(); event.stopImmediatePropagation(); openPicker();
    }
  }, true);
  document.addEventListener('keydown', event => {
    const openShortcut = event.ctrlKey && !event.altKey && !event.shiftKey &&
      event.key.toLowerCase() === 'o';
    const onDropzone = event.target.closest?.('#dropzone') && ['Enter',' '].includes(event.key);
    if (openShortcut || onDropzone) {
      event.preventDefault();event.stopImmediatePropagation();openPicker();
    }
  }, true);
  // Accept a sample dragged from the gallery OR a local file dropped in modal.
  for (const type of ['dragenter','dragover']) {
    dropArea?.addEventListener(type, event => {
      event.preventDefault();dropArea.classList.add('drag-over');
    });
  }
  dropArea?.addEventListener('dragleave', () => dropArea.classList.remove('drag-over'));
  dropArea?.addEventListener('drop', event => {
    event.preventDefault(); dropArea.classList.remove('drag-over');
    const url = event.dataTransfer?.getData('application/x-cxr-desktop-sample');
    if (url) {
      const matched = [...samples.normal,...samples.pneumonia].find(item => item.url === url);
      if (matched) useSample(matched);
    } else if (event.dataTransfer?.files?.length) {
      const file = event.dataTransfer.files[0];
      if (typeof window.chooseFile === 'function') window.chooseFile(file);
      closePicker();
    }
  });
  // Disable browser navigation when a file is dropped outside the dropzone.
  window.addEventListener('dragover', event => event.preventDefault());
  window.addEventListener('drop', event => event.preventDefault());
})();
"""


def _replace_once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f"Desktop UI: expected one occurrence of {old[:80]!r}; found {source.count(old)}")
    return source.replace(old, new, 1)


def render_desktop_html(html_source: str, gpu_name: str = "GPU NVIDIA") -> str:
    """Desktop presentation only; gpu_name retained for launcher compatibility."""
    page = _replace_once(html_source, '<html lang="id">', '<html lang="id" class="desktop-mode">')
    for old, new in {
        '<span class="header-pill"><span class="pill-dot" aria-hidden="true"></span>PROTOTIPE PENELITIAN</span>': '',
        'MODEL COMPARISON / S1 — S4': 'PERBANDINGAN MODEL / S1 — S4',
        'Bandingkan prapemrosesan, prediksi Normal/Pneumonia, dan wilayah perhatian model menggunakan Grad-CAM. Alurnya mengikuti penelitian MobileNetV2 dengan AHS, AMP, dan konversi FP16.': 'Pilih satu gambar X-ray, lalu lihat hasil dari empat model. Grad-CAM membantu menunjukkan bagian gambar yang diperhatikan model.',
        'Unggah citra CXR': 'Pilih gambar X-ray',
        'Tarik gambar ke sini': 'Tarik gambar ke sini',
        'atau klik untuk memilih gambar dari komputer': '<span class="desktop-example-hint">Belum punya gambar? <strong>Klik untuk pilih contoh Normal atau Pneumonia</strong></span>',
        'File maksimal 10 MB · tidak disimpan permanen': 'JPG, PNG, WEBP · maks. 10 MB',
        'PANDUAN UJI COBA': 'MENGENAL MODEL',
        'Cara mencoba demo': 'Cara pakainya',
        'Unggah citra untuk pratinjau asli': 'Gambar yang dipilih akan muncul di sini',
        'Unggah citra dan informasi eksperimen': 'Pilih gambar dan lihat perbandingan model',
        'Tiga langkah mencoba demo': 'Tiga langkah menggunakan aplikasi',
        'Keempat Grad-CAM tampil <strong>utuh tanpa dipotong</strong>, satu per satu. Bandingkan hasil prediksi dan skor kelas terpilih dari setiap model. Skor bukan kepastian diagnosis.': '',
        'Jangan unggah berkas yang mengandung identitas pasien.': 'Gunakan gambar tanpa identitas pasien.',
        '<span aria-hidden="true">·</span> Academic Research Prototype': '',
    }.items():
        if old != new:
            page = _replace_once(page, old, new)

    # Desktop has only ONE gallery entry point: the main image dropzone.
    # Remove the redundant resource panel from the right column entirely.
    section_start = '          <div class="sample-resource">'
    section_end = '\n        </div>\n      </section>'
    if page.count(section_start) != 1:
        raise ValueError('Desktop UI: sample-resource section not found exactly once')
    start = page.index(section_start)
    end = page.index(section_end, start)
    page = page[:start] + page[end:]
    page = _replace_once(
        page,
        'aria-label="Pilih citra X-ray untuk dianalisis"',
        'aria-label="Tarik gambar ke sini atau klik untuk melihat contoh Normal dan Pneumonia"',
    )

    modal_html = '''
  <dialog id="desktop-sample-modal" class="desktop-sample-modal" aria-labelledby="desktop-modal-title">
    <div class="desktop-modal-header">
      <div><p>PILIH GAMBAR</p><h2 id="desktop-modal-title">Mau coba gambar yang mana?</h2></div>
      <button id="desktop-modal-close" class="desktop-modal-close" type="button" aria-label="Tutup pilihan gambar">×</button>
    </div>
    <p class="desktop-modal-intro">Klik gambar contoh di bawah, atau pakai gambar dari komputer.</p>
    <div class="desktop-modal-tabs" role="tablist" aria-label="Kategori gambar contoh">
      <button type="button" role="tab" aria-controls="desktop-gallery" aria-selected="true" class="desktop-modal-tab" data-tab="normal">Normal</button>
      <button type="button" role="tab" aria-controls="desktop-gallery" aria-selected="false" tabindex="-1" class="desktop-modal-tab" data-tab="pneumonia">Pneumonia</button>
    </div>
    <div class="desktop-modal-content"><div id="desktop-gallery" class="desktop-gallery" role="tabpanel" aria-live="polite"><div class="desktop-gallery-empty">Membuka contoh gambar...</div></div></div>
    <div id="desktop-modal-drop" class="desktop-modal-bottom">
      <strong>Punya gambar sendiri?</strong>
      <p>Seret gambar ke sini, atau pilih dari komputer.</p>
      <button type="button" id="desktop-own-file" class="desktop-own-image">Pilih dari komputer</button>
    </div>
    <p class="desktop-modal-note">Kategori contoh mengikuti label dataset. Hasil aplikasi bukan diagnosis medis.</p>
  </dialog>
'''
    page = _replace_once(page, '</body>', modal_html + '<script id="desktop-ui-script">' + _DESKTOP_SCRIPT + '</script>\n</body>')
    page = _replace_once(page, '</head>', '<style id="desktop-ui-style">' + _DESKTOP_STYLE + '</style>\n</head>')
    return page
