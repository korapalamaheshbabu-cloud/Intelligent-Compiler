let editorInstance = null;
let currentLanguage = 'c';
let cachedPresets = null;

const EditorModule = {
  init() {
    const textarea = document.getElementById('codeEditorTextarea');
    if (!textarea) return;

    editorInstance = CodeMirror.fromTextArea(textarea, {
      lineNumbers: true,
      mode: 'text/x-csrc',
      theme: 'dracula',
      matchBrackets: true,
      autoCloseBrackets: true,
      tabSize: 4,
      indentUnit: 4,
      lineWrapping: true,
      viewportMargin: Infinity
    });

    editorInstance.on('change', () => {
      this.updateMetadata();
    });

    this.setupEventListeners();
    this.loadPresets();
  },

  setupEventListeners() {
    const langSelect = document.getElementById('languageSelect');
    if (langSelect) {
      langSelect.addEventListener('change', (e) => {
        this.setLanguage(e.target.value);
      });
    }

    const presetSelect = document.getElementById('presetSelect');
    if (presetSelect) {
      presetSelect.addEventListener('change', (e) => {
        this.loadSelectedPreset(e.target.value);
      });
    }

    const fileInput = document.getElementById('fileUploadInput');
    if (fileInput) {
      fileInput.addEventListener('change', (e) => {
        if (e.target.files && e.target.files[0]) {
          this.handleFileUpload(e.target.files[0]);
        }
      });
    }

    const clearBtn = document.getElementById('btnClearCode');
    if (clearBtn) {
      clearBtn.addEventListener('click', () => {
        this.clearCode();
      });
    }
  },

  async loadPresets() {
    try {
      const data = await API.getPresets();
      cachedPresets = data.presets;
      this.populatePresetDropdown();
      // Load default C preset on startup
      this.loadSelectedPreset('c.memory_leak_and_dead_code');
    } catch (err) {
      console.warn('Could not load presets:', err);
    }
  },

  populatePresetDropdown() {
    const select = document.getElementById('presetSelect');
    if (!select || !cachedPresets) return;

    select.innerHTML = '<option value="">-- Choose Sample Preset --</option>';

    for (const [lang, samples] of Object.entries(cachedPresets)) {
      const group = document.createElement('optgroup');
      group.label = lang.toUpperCase();
      for (const [key, sample] of Object.entries(samples)) {
        const opt = document.createElement('option');
        opt.value = `${lang}.${key}`;
        opt.textContent = sample.title;
        group.appendChild(opt);
      }
      select.appendChild(group);
    }
  },

  loadSelectedPreset(key) {
    if (!key || !cachedPresets) return;
    const [lang, presetKey] = key.split('.');
    if (cachedPresets[lang] && cachedPresets[lang][presetKey]) {
      const preset = cachedPresets[lang][presetKey];
      this.setLanguage(lang);
      const langSelect = document.getElementById('languageSelect');
      if (langSelect) langSelect.value = lang;
      
      this.setCode(preset.code);
      this.setFilePill(preset.title, lang, preset.code.length);
      App.showToast(`Loaded preset: ${preset.title}`, 'info');
    }
  },

  setLanguage(lang) {
    currentLanguage = lang.toLowerCase();
    let mode = 'text/x-csrc';
    if (currentLanguage === 'cpp') mode = 'text/x-c++src';
    else if (currentLanguage === 'python') mode = 'text/x-python';

    if (editorInstance) {
      editorInstance.setOption('mode', mode);
    }
    this.updateMetadata();
  },

  getCode() {
    return editorInstance ? editorInstance.getValue() : '';
  },

  setCode(code) {
    if (editorInstance) {
      editorInstance.setValue(code);
      this.updateMetadata();
    }
  },

  clearCode() {
    if (editorInstance) {
      editorInstance.setValue('');
      this.setFilePill('Untitled', currentLanguage, 0);
      this.updateMetadata();
      App.showToast('Editor cleared', 'info');
    }
  },

  async handleFileUpload(file) {
    try {
      App.showToast(`Uploading ${file.name}...`, 'info');
      const res = await API.uploadFile(file);
      this.setLanguage(res.language);
      
      const langSelect = document.getElementById('languageSelect');
      if (langSelect) langSelect.value = res.language;

      this.setCode(res.code);
      this.setFilePill(res.filename, res.language, res.code.length);
      App.showToast(`Successfully uploaded ${res.filename}`, 'success');
    } catch (err) {
      App.showToast(`Upload failed: ${err.message}`, 'error');
    }
  },

  setFilePill(filename, language, bytes) {
    const pill = document.getElementById('fileInfoPill');
    if (!pill) return;
    pill.innerHTML = `<i class="fa-solid fa-file-code"></i> File: <span>${filename}</span> | Lang: <span>${language.toUpperCase()}</span> | Size: <span>${bytes} B</span>`;
  },

  updateMetadata() {
    const code = this.getCode();
    const lines = code ? code.split('\n').length : 0;
    const chars = code.length;

    const locEl = document.getElementById('editorLocCount');
    if (locEl) locEl.textContent = `${lines} lines, ${chars} chars`;
  },

  setConsoleOutput(stdout, stderr, execTime, isError = false) {
    const consoleEl = document.getElementById('consoleOutputText');
    const badgeEl = document.getElementById('consoleStatusBadge');
    const timeEl = document.getElementById('consoleExecTime');

    if (!consoleEl) return;

    if (isError) {
      consoleEl.className = 'console-output error';
      consoleEl.textContent = stderr || stdout || 'Execution Error';
      if (badgeEl) {
        badgeEl.className = 'badge badge-danger';
        badgeEl.textContent = 'FAILED';
      }
    } else {
      consoleEl.className = 'console-output';
      consoleEl.textContent = stdout || (stderr ? `[STDERR]\n${stderr}` : 'Program completed with no output.');
      if (badgeEl) {
        badgeEl.className = 'badge badge-success';
        badgeEl.textContent = 'SUCCESS (Code 0)';
      }
    }

    if (timeEl && execTime !== undefined) {
      timeEl.textContent = `⏱ ${execTime} ms`;
    }
  }
};
