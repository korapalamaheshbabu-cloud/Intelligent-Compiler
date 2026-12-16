const SyntaxView = {
  render(syntaxData) {
    if (!syntaxData) return;

    // 1. Status Banner
    const statusBanner = document.getElementById('syntaxStatusBanner');
    if (statusBanner) {
      if (syntaxData.is_valid && syntaxData.error_count === 0) {
        statusBanner.className = 'card';
        statusBanner.style.borderLeft = '4px solid var(--accent-emerald)';
        statusBanner.innerHTML = `
          <div style="display:flex; align-items:center; gap:16px;">
            <div style="width:44px; height:44px; border-radius:50%; background:rgba(16,185,129,0.15); display:flex; align-items:center; justify-content:center; color:#34d399; font-size:1.3rem;">
              <i class="fa-solid fa-circle-check"></i>
            </div>
            <div>
              <h3 style="color:#fff; font-size:1.1rem; margin-bottom:4px;">Lexical & Syntax Verification Passed</h3>
              <p style="color:var(--text-muted); font-size:0.88rem;">Zero syntax errors detected. Bracket validation and token structure are fully balanced and conform to compiler specifications.</p>
            </div>
          </div>
        `;
      } else {
        statusBanner.className = 'card';
        statusBanner.style.borderLeft = '4px solid var(--accent-rose)';
        statusBanner.innerHTML = `
          <div style="display:flex; align-items:center; gap:16px;">
            <div style="width:44px; height:44px; border-radius:50%; background:rgba(239,68,68,0.15); display:flex; align-items:center; justify-content:center; color:#f87171; font-size:1.3rem;">
              <i class="fa-solid fa-triangle-exclamation"></i>
            </div>
            <div>
              <h3 style="color:#fff; font-size:1.1rem; margin-bottom:4px;">${syntaxData.error_count} Syntax Issue(s) Detected</h3>
              <p style="color:var(--text-muted); font-size:0.88rem;">Compiler identified syntax errors, missing semicolons, or unbalanced delimiters that require correction.</p>
            </div>
          </div>
        `;
      }
    }

    // 2. Bracket Checklist
    const bracketBox = document.getElementById('bracketChecklistBox');
    if (bracketBox && syntaxData.bracket_analysis) {
      const stats = syntaxData.bracket_analysis.stats || {};
      const isValid = syntaxData.bracket_analysis.is_valid;
      bracketBox.innerHTML = `
        <div style="display:flex; gap:20px; flex-wrap:wrap;">
          <div class="file-info-pill">
            <i class="fa-solid fa-${isValid ? 'check-circle' : 'circle-xmark'}" style="color:${isValid ? '#34d399' : '#f87171'}"></i>
            Parentheses <span>( ) : ${stats.parentheses_pairs || 0} pairs</span>
          </div>
          <div class="file-info-pill">
            <i class="fa-solid fa-${isValid ? 'check-circle' : 'circle-xmark'}" style="color:${isValid ? '#34d399' : '#f87171'}"></i>
            Braces <span>{ } : ${stats.braces_pairs || 0} pairs</span>
          </div>
          <div class="file-info-pill">
            <i class="fa-solid fa-${isValid ? 'check-circle' : 'circle-xmark'}" style="color:${isValid ? '#34d399' : '#f87171'}"></i>
            Square Brackets <span>[ ] : ${stats.brackets_pairs || 0} pairs</span>
          </div>
        </div>
      `;
    }

    // 3. Errors Table
    const errorTableBody = document.querySelector('#syntaxErrorsTable tbody');
    if (errorTableBody) {
      if (!syntaxData.errors || syntaxData.errors.length === 0) {
        errorTableBody.innerHTML = `<tr><td colspan="5" style="text-align:center; color:var(--text-muted); padding:20px;">No syntax errors found in current source code.</td></tr>`;
      } else {
        errorTableBody.innerHTML = syntaxData.errors.map(err => `
          <tr>
            <td><span class="badge badge-primary">L ${err.line || '-'}:${err.col || '-'}</span></td>
            <td><span class="badge badge-danger">${err.type || 'SYNTAX_ERROR'}</span></td>
            <td style="color:#f8fafc; font-weight:500;">${this.escapeHtml(err.message)}</td>
            <td><code style="background:#0c111d; padding:2px 6px; border-radius:4px; font-size:0.8rem; color:#fca5a5;">${this.escapeHtml(err.snippet || '')}</code></td>
            <td style="color:#60a5fa; font-size:0.85rem;">${this.escapeHtml(err.fix || 'Check syntax')}</td>
          </tr>
        `).join('');
      }
    }

    // 4. Token Summary Cards
    const summary = syntaxData.token_summary || {};
    const setVal = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    setVal('tokCountTotal', summary.total_tokens || 0);
    setVal('tokCountKeywords', summary.keywords || 0);
    setVal('tokCountIdentifiers', summary.identifiers || 0);
    setVal('tokCountOperators', summary.operators || 0);
    setVal('tokCountLiterals', summary.literals || 0);

    // 5. Token Explorer Table
    const tokenTableBody = document.querySelector('#tokensExplorerTable tbody');
    if (tokenTableBody && syntaxData.tokens) {
      tokenTableBody.innerHTML = syntaxData.tokens.map(tok => `
        <tr>
          <td><span class="badge ${this.getTokenBadgeClass(tok.type)}">${tok.type}</span></td>
          <td><code style="background:#0c111d; padding:2px 8px; border-radius:4px; font-weight:600; color:#e2e8f0;">${this.escapeHtml(tok.value)}</code></td>
          <td style="color:var(--text-muted);">${tok.category || '-'}</td>
          <td>Line ${tok.line}, Col ${tok.col}</td>
        </tr>
      `).join('');
    }

    // 6. Symbols Table
    const symbolTableBody = document.querySelector('#symbolTable tbody');
    if (symbolTableBody && syntaxData.symbols) {
      if (syntaxData.symbols.length === 0) {
        symbolTableBody.innerHTML = `<tr><td colspan="6" style="text-align:center; color:var(--text-muted); padding:20px;">No symbols extracted.</td></tr>`;
      } else {
        symbolTableBody.innerHTML = syntaxData.symbols.map(sym => `
          <tr>
            <td><b style="color:#fff;">${this.escapeHtml(sym.name)}</b></td>
            <td><span class="badge badge-primary">${sym.kind}</span></td>
            <td><code style="color:#38bdf8;">${sym.type}</code></td>
            <td><span class="badge ${sym.scope === 'global' ? 'badge-warning' : 'badge-primary'}">${sym.scope}</span></td>
            <td>Line ${sym.line}</td>
            <td>
              <span class="badge ${sym.is_used ? 'badge-success' : 'badge-danger'}">
                <i class="fa-solid fa-${sym.is_used ? 'check' : 'xmark'}"></i> ${sym.is_used ? 'In Use' : 'UNUSED'}
              </span>
            </td>
          </tr>
        `).join('');
      }
    }
  },

  getTokenBadgeClass(type) {
    switch (type) {
      case 'KEYWORD': return 'badge-primary';
      case 'IDENTIFIER': return 'badge-warning';
      case 'OPERATOR': return 'badge-success';
      case 'NUMBER':
      case 'STRING_LITERAL': return 'badge-primary';
      default: return 'badge-primary';
    }
  },

  escapeHtml(str) {
    if (!str) return '';
    return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
};
