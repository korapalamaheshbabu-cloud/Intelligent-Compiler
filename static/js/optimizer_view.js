let lastOptimizedCode = '';

const OptimizerView = {
  render(optData) {
    if (!optData) return;
    lastOptimizedCode = optData.optimized_code || '';

    // 1. Stats Bar
    const stats = optData.stats || {};
    const setVal = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    setVal('optCountTotal', optData.optimizations_count || 0);
    setVal('optLocDelta', `${stats.loc_before || 0} → ${stats.loc_after || 0} (${stats.loc_reduction || 0} LOC saved)`);
    setVal('optCharReduction', `${stats.char_reduction_pct || 0}%`);
    setVal('optMemSaved', `${stats.memory_saved_bytes || 0} Bytes`);

    // 2. Render Side-by-Side Diff
    const origBox = document.getElementById('diffOriginalCode');
    const optBox = document.getElementById('diffOptimizedCode');

    if (origBox && optBox) {
      const origLines = (optData.original_code || '').split('\n');
      const optLines = (optData.optimized_code || '').split('\n');

      origBox.innerHTML = origLines.map((line, idx) => `
        <div class="diff-line">
          <span class="diff-line-number">${idx + 1}</span>
          <span class="diff-line-text">${this.escapeHtml(line)}</span>
        </div>
      `).join('');

      optBox.innerHTML = optLines.map((line, idx) => `
        <div class="diff-line">
          <span class="diff-line-number">${idx + 1}</span>
          <span class="diff-line-text">${this.escapeHtml(line)}</span>
        </div>
      `).join('');
    }

    // 3. Render Applied Optimizations Timeline
    const timeline = document.getElementById('appliedOptimizationsList');
    if (timeline) {
      const opts = optData.optimizations || [];
      if (opts.length === 0) {
        timeline.innerHTML = `<div class="card" style="text-align:center; color:var(--text-muted);"><i class="fa-solid fa-wand-magic-sparkles"></i> Code is already optimized! Zero redundant patterns found.</div>`;
      } else {
        timeline.innerHTML = opts.map(o => {
          let cardClass = 'opt-card';
          if (o.type === 'CONSTANT_FOLDING') cardClass += ' opt-fold';
          else if (o.type.includes('DEAD') || o.type.includes('UNREACHABLE')) cardClass += ' opt-dead';
          else if (o.type.includes('UNUSED')) cardClass += ' opt-var';
          else cardClass += ' opt-ident';

          return `
            <div class="${cardClass}">
              <div class="opt-header">
                <span class="opt-title">
                  <i class="fa-solid fa-circle-check" style="color:var(--accent-blue); margin-right:6px;"></i>
                  ${o.title}
                </span>
                <span class="opt-badge">Line ${o.line || '-'}</span>
              </div>
              <p class="opt-desc">${o.explanation}</p>
              ${o.original && o.optimized ? `
                <div class="opt-snippet-box">
                  <span class="snippet-before">${this.escapeHtml(o.original)}</span>
                  <span class="snippet-arrow">➜</span>
                  <span class="snippet-after">${this.escapeHtml(o.optimized)}</span>
                </div>
              ` : ''}
            </div>
          `;
        }).join('');
      }
    }

    // Setup action buttons
    const copyBtn = document.getElementById('btnCopyOptimized');
    if (copyBtn) {
      copyBtn.onclick = () => {
        if (!lastOptimizedCode) return;
        navigator.clipboard.writeText(lastOptimizedCode);
        App.showToast('Optimized code copied to clipboard!', 'success');
      };
    }

    const loadBtn = document.getElementById('btnLoadOptimizedToWorkspace');
    if (loadBtn) {
      loadBtn.onclick = () => {
        if (!lastOptimizedCode) return;
        EditorModule.setCode(lastOptimizedCode);
        App.switchTab('workspace');
        App.showToast('Loaded optimized code into Workspace editor', 'success');
      };
    }
  },

  escapeHtml(str) {
    if (!str) return '';
    return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
};
