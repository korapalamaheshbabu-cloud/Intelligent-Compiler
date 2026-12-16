let currentFullAnalysis = null;

const App = {
  init() {
    this.setupNavigation();
    this.setupActionButtons();
    this.loadDashboardStats();

    // Initialize Editor
    EditorModule.init();

    // Periodically refresh stats
    setInterval(() => {
      if (document.getElementById('view-home').classList.contains('active')) {
        this.loadDashboardStats();
      }
    }, 15000);
  },

  setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
      item.addEventListener('click', (e) => {
        e.preventDefault();
        const tab = item.getAttribute('data-tab');
        if (tab) this.switchTab(tab);
      });
    });
  },

  switchTab(tabName) {
    document.querySelectorAll('.nav-item').forEach(item => {
      item.classList.toggle('active', item.getAttribute('data-tab') === tabName);
    });

    document.querySelectorAll('.page-view').forEach(view => {
      view.classList.toggle('active', view.id === `view-${tabName}`);
    });

    // Update Top Title
    const titles = {
      'home': 'System Overview & Metrics',
      'workspace': 'Compiler Workspace & Execution',
      'syntax': 'Lexical & Syntax Diagnostic Engine',
      'memory': 'Memory Footprint & Allocation Profiler',
      'optimizer': 'Intelligent Optimization & Code Diff',
      'benchmark': 'Performance Evaluation & Benchmarking',
      'reports': 'Automated College Project Verification Report'
    };
    const titleEl = document.getElementById('currentViewTitle');
    if (titleEl) titleEl.textContent = titles[tabName] || 'Compiler Dashboard';

    // Refresh CodeMirror if switching to workspace
    if (tabName === 'workspace' && editorInstance) {
      setTimeout(() => editorInstance.refresh(), 50);
    }

    // Refresh dashboard stats if switching to home
    if (tabName === 'home') {
      this.loadDashboardStats();
    }
  },

  setupActionButtons() {
    // 1. Full Pipeline Button
    const btnFull = document.getElementById('btnRunFullPipeline');
    if (btnFull) {
      btnFull.addEventListener('click', () => this.runFullPipeline());
    }

    // 2. Syntax Only Button
    const btnSyntax = document.getElementById('btnRunSyntax');
    if (btnSyntax) {
      btnSyntax.addEventListener('click', () => this.runSyntaxOnly());
    }

    // 3. Memory Only Button
    const btnMemory = document.getElementById('btnRunMemory');
    if (btnMemory) {
      btnMemory.addEventListener('click', () => this.runMemoryOnly());
    }

    // 4. Optimize Only Button
    const btnOptimize = document.getElementById('btnRunOptimize');
    if (btnOptimize) {
      btnOptimize.addEventListener('click', () => this.runOptimizeOnly());
    }

    // 5. Run Program Button
    const btnRun = document.getElementById('btnRunCode');
    if (btnRun) {
      btnRun.addEventListener('click', () => this.runProgramDirect());
    }

    // 6. Quick Launch from Home
    const btnQuickStart = document.getElementById('btnHomeQuickStart');
    if (btnQuickStart) {
      btnQuickStart.addEventListener('click', () => this.switchTab('workspace'));
    }

    // 7. Clear History Button
    const btnClearHist = document.getElementById('btnClearHistory');
    if (btnClearHist) {
      btnClearHist.addEventListener('click', async () => {
        if (confirm('Are you sure you want to clear all analysis history?')) {
          await API.clearHistory();
          this.loadDashboardStats();
          this.showToast('Analysis history cleared', 'info');
        }
      });
    }
  },

  async runFullPipeline() {
    const code = EditorModule.getCode();
    const lang = currentLanguage;

    if (!code.trim()) {
      this.showToast('Please enter or load source code first', 'error');
      return;
    }

    this.showToast('Executing Intelligent Compiler Pipeline...', 'info');
    this.setButtonLoading('btnRunFullPipeline', true, 'Analyzing...');

    try {
      const res = await API.runFullAnalysis(code, lang, 'Full Optimization Run');
      currentFullAnalysis = res;

      // Update all modules
      SyntaxView.render(res.syntax);
      MemoryView.render(res.memory);
      OptimizerView.render(res.optimization);
      if (res.benchmark) {
        BenchmarkView.render(res.benchmark);
        // Also update console
        EditorModule.setConsoleOutput(
          res.benchmark.optimized.stdout || res.benchmark.original.stdout,
          res.benchmark.optimized.stderr,
          res.benchmark.optimized.avg_time_ms,
          !res.benchmark.success
        );
      }

      // Update Report preview
      const reportPayload = {
        id: res.id,
        language: lang,
        loc_before: res.optimization.stats.loc_before,
        loc_after: res.optimization.stats.loc_after,
        char_reduction_pct: res.optimization.stats.char_reduction_pct,
        syntax_errors_count: res.syntax.error_count,
        memory_allocated_before: res.memory.total_allocated_bytes,
        memory_allocated_after: res.memory.optimized_estimated_bytes,
        memory_saved_bytes: res.memory.wasted_bytes,
        exec_time_orig: res.benchmark ? res.benchmark.original.avg_time_ms : 0.0,
        exec_time_opt: res.benchmark ? res.benchmark.optimized.avg_time_ms : 0.0,
        time_reduction_pct: res.benchmark ? res.benchmark.improvements.time_reduction_pct : 0.0,
        speedup_factor: res.benchmark ? res.benchmark.improvements.speedup_factor : 1.0,
        peak_mem_orig: res.benchmark ? res.benchmark.original.avg_memory_kb : 0.0,
        peak_mem_opt: res.benchmark ? res.benchmark.optimized.avg_memory_kb : 0.0,
        mem_reduction_pct: res.benchmark ? res.benchmark.improvements.memory_reduction_pct : 0.0,
        optimizations_count: res.optimization.optimizations_count,
        optimizations: res.optimization.optimizations
      };
      ReportsView.render(reportPayload);

      this.showToast(`Analysis Complete! ${res.optimization.optimizations_count} optimizations applied.`, 'success');
      
      // Auto navigate to optimization diff or benchmark view
      this.switchTab('optimizer');
    } catch (err) {
      this.showToast(`Pipeline error: ${err.message}`, 'error');
    } finally {
      this.setButtonLoading('btnRunFullPipeline', false, '<i class="fa-solid fa-bolt"></i> Run Full Intelligent Pipeline');
    }
  },

  async runSyntaxOnly() {
    const code = EditorModule.getCode();
    const lang = currentLanguage;
    if (!code.trim()) { this.showToast('Please enter source code', 'error'); return; }

    this.showToast('Parsing syntax and tokens...', 'info');
    try {
      const res = await API.analyzeSyntax(code, lang);
      SyntaxView.render(res);
      this.switchTab('syntax');
      this.showToast(res.is_valid ? 'Syntax verified: 0 errors' : `${res.error_count} syntax errors found`, res.is_valid ? 'success' : 'error');
    } catch (err) {
      this.showToast(`Syntax check failed: ${err.message}`, 'error');
    }
  },

  async runMemoryOnly() {
    const code = EditorModule.getCode();
    const lang = currentLanguage;
    if (!code.trim()) { this.showToast('Please enter source code', 'error'); return; }

    this.showToast('Analyzing memory allocation...', 'info');
    try {
      const res = await API.analyzeMemory(code, lang);
      MemoryView.render(res.memory);
      this.switchTab('memory');
      this.showToast(`Memory analyzed: ${res.memory.wasted_bytes} B wasted in unused variables`, 'info');
    } catch (err) {
      this.showToast(`Memory analysis failed: ${err.message}`, 'error');
    }
  },

  async runOptimizeOnly() {
    const code = EditorModule.getCode();
    const lang = currentLanguage;
    if (!code.trim()) { this.showToast('Please enter source code', 'error'); return; }

    this.showToast('Applying compiler optimizations...', 'info');
    try {
      const res = await API.optimizeCode(code, lang);
      OptimizerView.render(res.optimization);
      this.switchTab('optimizer');
      this.showToast(`Optimized: ${res.optimization.optimizations_count} enhancements applied!`, 'success');
    } catch (err) {
      this.showToast(`Optimization failed: ${err.message}`, 'error');
    }
  },

  async runProgramDirect() {
    const code = EditorModule.getCode();
    const lang = currentLanguage;
    if (!code.trim()) { this.showToast('Please enter source code', 'error'); return; }

    this.showToast('Compiling and executing in sandbox...', 'info');
    this.setButtonLoading('btnRunCode', true, 'Running...');
    try {
      const res = await API.runProgram(code, lang);
      const r = res.result;
      EditorModule.setConsoleOutput(r.stdout, r.stderr || r.error, r.execution_time_ms, !r.success);
      this.showToast(r.success ? `Program ran in ${r.execution_time_ms} ms` : 'Execution encountered an error', r.success ? 'success' : 'error');
    } catch (err) {
      EditorModule.setConsoleOutput('', err.message, 0, true);
      this.showToast(`Run error: ${err.message}`, 'error');
    } finally {
      this.setButtonLoading('btnRunCode', false, '<i class="fa-solid fa-play"></i> Run Code');
    }
  },

  async loadDashboardStats() {
    try {
      const res = await API.getDashboardStats();
      const s = res.stats;

      const setVal = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
      setVal('homeTotalAnalyzed', s.total_analyzed || 0);
      setVal('homeSuccessOpts', s.successful_optimizations || 0);
      setVal('homeErrorsDetected', s.total_errors_detected || 0);
      setVal('homeMemorySaved', `${s.total_memory_saved_bytes || 0} B`);
      setVal('homeAvgSpeedup', `${s.avg_speedup || 1.0}x`);

      // Render History Table
      const histTbody = document.querySelector('#homeHistoryTable tbody');
      if (histTbody) {
        const hist = s.recent_history || [];
        if (hist.length === 0) {
          histTbody.innerHTML = `<tr><td colspan="6" style="text-align:center; color:var(--text-muted); padding:20px;">No programs analyzed yet. Click "Quick Start Compiler" to analyze your first code!</td></tr>`;
        } else {
          histTbody.innerHTML = hist.map(h => `
            <tr>
              <td><span style="color:var(--text-dim); font-size:0.8rem;">#${h.id}</span></td>
              <td>${h.timestamp}</td>
              <td><span class="badge badge-primary">${h.language.toUpperCase()}</span></td>
              <td><b>${h.memory_saved_bytes} B</b></td>
              <td><span class="badge badge-success">${h.speedup_factor}x</span></td>
              <td>
                <button class="btn btn-secondary btn-sm" onclick="App.loadHistoryItem(${h.id})">
                  <i class="fa-solid fa-folder-open"></i> Load
                </button>
              </td>
            </tr>
          `).join('');
        }
      }
    } catch (err) {
      console.warn('Dashboard stats error:', err);
    }
  },

  async loadHistoryItem(id) {
    try {
      this.showToast(`Loading analysis record #${id}...`, 'info');
      const res = await API.getHistoryItem(id);
      const rec = res.record;
      if (rec) {
        EditorModule.setLanguage(rec.language);
        const langSelect = document.getElementById('languageSelect');
        if (langSelect) langSelect.value = rec.language;

        EditorModule.setCode(rec.original_code);
        EditorModule.setFilePill(`History_Run_${id}`, rec.language, rec.original_code.length);

        if (rec.full_data) {
          const fd = rec.full_data;
          if (fd.syntax_errors) SyntaxView.render({ is_valid: fd.syntax_errors_count === 0, error_count: fd.syntax_errors_count, errors: fd.syntax_errors });
          if (fd.memory_analysis) MemoryView.render(fd.memory_analysis);
          if (fd.optimizations) OptimizerView.render({ original_code: rec.original_code, optimized_code: rec.optimized_code, optimizations: fd.optimizations, optimizations_count: rec.optimizations_count, stats: { loc_before: rec.loc_before, loc_after: rec.loc_after, char_reduction_pct: rec.char_reduction_pct, memory_saved_bytes: rec.memory_saved_bytes } });
          if (fd.benchmark) BenchmarkView.render(fd.benchmark);
          ReportsView.render(rec);
        }

        this.switchTab('workspace');
        this.showToast(`Loaded record #${id} successfully!`, 'success');
      }
    } catch (err) {
      this.showToast(`Failed to load history: ${err.message}`, 'error');
    }
  },

  setButtonLoading(id, isLoading, text) {
    const btn = document.getElementById(id);
    if (!btn) return;
    btn.disabled = isLoading;
    btn.innerHTML = isLoading ? `<i class="fa-solid fa-spinner fa-spin"></i> ${text}` : text;
  },

  showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    let icon = 'info-circle';
    if (type === 'success') icon = 'circle-check';
    if (type === 'error') icon = 'triangle-exclamation';

    toast.innerHTML = `
      <i class="fa-solid fa-${icon}"></i>
      <span>${message}</span>
    `;

    container.appendChild(toast);
    setTimeout(() => {
      toast.style.animation = 'slideInRight 0.3s ease reverse';
      setTimeout(() => toast.remove(), 280);
    }, 3500);
  }
};

document.addEventListener('DOMContentLoaded', () => {
  App.init();
});
