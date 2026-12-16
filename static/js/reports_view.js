let currentReportId = null;

const ReportsView = {
  render(fullData) {
    if (!fullData) return;
    currentReportId = fullData.id || null;

    const paper = document.getElementById('reportPreviewPaper');
    if (!paper) return;

    const timestamp = new Date().toLocaleString();
    const lang = (fullData.language || 'c').toUpperCase();
    const locBefore = fullData.loc_before || 0;
    const locAfter = fullData.loc_after || 0;
    const memSaved = fullData.memory_saved_bytes || 0;
    const speedup = fullData.speedup_factor || 1.0;
    const timeRed = fullData.time_reduction_pct || 0.0;
    const optsCount = fullData.optimizations_count || 0;

    paper.innerHTML = `
      <div style="border-bottom: 2px solid #3b82f6; padding-bottom: 16px; margin-bottom: 24px;">
        <div style="display:flex; justify-content:space-between; align-items:flex-start;">
          <div>
            <h1 style="font-size: 1.8rem; font-weight:800; color: #0f172a; margin-bottom:4px;">INTELLIGENT COMPILER</h1>
            <h2 style="font-size: 1.05rem; font-weight:600; color: #475569;">Memory-Efficient Code Analysis and Performance Enhancement</h2>
          </div>
          <div style="text-align:right;">
            <span style="background:#e0f2fe; color:#0369a1; padding:4px 12px; border-radius:20px; font-weight:700; font-size:0.8rem;">ACADEMIC PROJECT REPORT</span>
            <p style="font-size:0.8rem; color:#64748b; margin-top:6px;">Generated: ${timestamp}</p>
          </div>
        </div>
      </div>

      <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:16px; margin-bottom:24px;">
        <h3 style="font-size:0.95rem; font-weight:700; color:#1e293b; margin-bottom:8px;">Project & Analysis Metadata</h3>
        <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap:12px; font-size:0.88rem;">
          <div><b>Target Language:</b> ${lang}</div>
          <div><b>Lines of Code:</b> ${locBefore} LOC ➔ ${locAfter} LOC</div>
          <div><b>Compiler Optimizations:</b> ${optsCount} Applied</div>
          <div><b>Execution Speedup:</b> ${speedup}x Faster (${timeRed}% Reduction)</div>
        </div>
      </div>

      <h3 style="font-size:1.1rem; color:#0f172a; margin-bottom:12px;">1. Performance Evaluation Summary</h3>
      <table>
        <thead>
          <tr>
            <th>Evaluation Metric</th>
            <th>Original Program</th>
            <th>Optimized Program</th>
            <th>Improvement Gain</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><b>Execution Time</b></td>
            <td>${fullData.exec_time_orig || 0} ms</td>
            <td>${fullData.exec_time_opt || 0} ms</td>
            <td><b style="color:#059669;">${timeRed}% faster (${speedup}x)</b></td>
          </tr>
          <tr>
            <td><b>Static Memory Allocated</b></td>
            <td>${fullData.memory_allocated_before || 0} Bytes</td>
            <td>${fullData.memory_allocated_after || 0} Bytes</td>
            <td><b style="color:#059669;">${memSaved} Bytes Saved</b></td>
          </tr>
          <tr>
            <td><b>Peak Memory (RSS)</b></td>
            <td>${fullData.peak_mem_orig || 0} KB</td>
            <td>${fullData.peak_mem_opt || 0} KB</td>
            <td>${fullData.mem_reduction_pct || 0}% change</td>
          </tr>
          <tr>
            <td><b>Code Volume</b></td>
            <td>${locBefore} LOC</td>
            <td>${locAfter} LOC</td>
            <td>${fullData.char_reduction_pct || 0}% Char Reduction</td>
          </tr>
        </tbody>
      </table>

      <h3 style="font-size:1.1rem; color:#0f172a; margin-top:24px; margin-bottom:12px;">2. Syntax & Lexical Verification</h3>
      <p style="font-size:0.9rem; color:#475569; margin-bottom:12px;">
        ${fullData.syntax_errors_count === 0 
          ? 'Zero syntax errors detected. All opening brackets, braces, and statement terminations matched language grammar specifications.' 
          : `${fullData.syntax_errors_count} syntax irregularities were detected during parsing.`}
      </p>

      <h3 style="font-size:1.1rem; color:#0f172a; margin-top:24px; margin-bottom:12px;">3. Applied Compiler Optimizations</h3>
      <p style="font-size:0.9rem; color:#475569; margin-bottom:12px;">
        The intelligent compiler engine applied dead code elimination, constant folding, unused variable removals, and algebraic identity reductions:
      </p>
      <table>
        <thead>
          <tr>
            <th>Line</th>
            <th>Optimization Class</th>
            <th>Transformation Details</th>
          </tr>
        </thead>
        <tbody>
          ${(fullData.optimizations && fullData.optimizations.length) ? fullData.optimizations.map(o => `
            <tr>
              <td>Line ${o.line || '-'}</td>
              <td><b>${o.title}</b></td>
              <td>${o.explanation}</td>
            </tr>
          `).join('') : '<tr><td colspan="3" style="text-align:center;">No transformations needed.</td></tr>'}
        </tbody>
      </table>

      <div style="margin-top:32px; padding-top:16px; border-top:1px solid #e2e8f0; display:flex; justify-content:space-between; font-size:0.8rem; color:#64748b;">
        <span>Intelligent Compiler Framework • Academic Research System</span>
        <span>Verified Automated Report</span>
      </div>
    `;

    // Connect Download PDF Button
    const downloadBtn = document.getElementById('btnDownloadReportPdf');
    if (downloadBtn) {
      downloadBtn.onclick = () => {
        if (currentReportId) {
          window.location.href = API.getPdfUrl(currentReportId);
        } else {
          window.print();
        }
      };
    }
  }
};
