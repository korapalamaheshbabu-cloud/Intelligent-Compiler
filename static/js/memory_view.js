let chartMemType = null;
let chartMemVar = null;
let chartMemComparison = null;

const MemoryView = {
  render(memData) {
    if (!memData) return;

    // 1. Metric cards
    const setVal = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    setVal('memTotalAllocated', `${memData.total_allocated_bytes || 0} B`);
    setVal('memWastedBytes', `${memData.wasted_bytes || 0} B`);
    setVal('memWastePct', `${memData.waste_percentage || 0}%`);
    setVal('memOptimizedBytes', `${memData.optimized_estimated_bytes || 0} B`);

    // 2. Unused Variables Table
    const unusedTbody = document.querySelector('#unusedVariablesTable tbody');
    if (unusedTbody) {
      const unusedList = memData.unused_variables || [];
      if (unusedList.length === 0) {
        unusedTbody.innerHTML = `<tr><td colspan="5" style="text-align:center; color:var(--text-muted); padding:20px;"><i class="fa-solid fa-circle-check" style="color:#10b981;"></i> No unused variables detected! Memory footprint is clean.</td></tr>`;
      } else {
        unusedTbody.innerHTML = unusedList.map(u => `
          <tr>
            <td><b style="color:#f87171;">${u.name}</b></td>
            <td><code style="color:#38bdf8;">${u.type}</code></td>
            <td>Line ${u.line} (${u.scope})</td>
            <td><b>${u.size_bytes} Bytes</b></td>
            <td><span class="badge badge-success">+${u.size_bytes} B Saveable</span></td>
          </tr>
        `).join('');
      }
    }

    // 3. All Variables Table
    const varsTbody = document.querySelector('#allVariablesTable tbody');
    if (varsTbody) {
      const varList = memData.variables || [];
      if (varList.length === 0) {
        varsTbody.innerHTML = `<tr><td colspan="6" style="text-align:center; color:var(--text-muted); padding:20px;">No variables found.</td></tr>`;
      } else {
        varsTbody.innerHTML = varList.map(v => `
          <tr>
            <td><b style="color:#fff;">${v.name}</b></td>
            <td><code style="color:#38bdf8;">${v.type}</code></td>
            <td>${v.is_array ? `${v.elements_count} items` : 'Scalar'}</td>
            <td>${v.size_bytes} B</td>
            <td><span class="badge badge-primary">${v.segment}</span></td>
            <td>
              <span class="badge ${v.is_used ? 'badge-success' : 'badge-danger'}">
                ${v.status}
              </span>
            </td>
          </tr>
        `).join('');
      }
    }

    // 4. Memory Recommendations
    const recsBox = document.getElementById('memoryRecommendationsBox');
    if (recsBox) {
      const recs = memData.recommendations || [];
      if (recs.length === 0) {
        recsBox.innerHTML = `<p style="color:var(--text-muted);">No recommendations at this time.</p>`;
      } else {
        recsBox.innerHTML = recs.map(r => `
          <div class="opt-card ${r.severity === 'CRITICAL' ? 'opt-dead' : (r.severity === 'HIGH' ? 'opt-fold' : 'opt-var')}">
            <div class="opt-header">
              <span class="opt-title">${r.title}</span>
              <span class="badge ${r.severity === 'CRITICAL' ? 'badge-danger' : (r.severity === 'HIGH' ? 'badge-warning' : 'badge-success')}">${r.severity}</span>
            </div>
            <p class="opt-desc">${r.description}</p>
          </div>
        `).join('');
      }
    }

    // 5. Render Charts
    this.renderCharts(memData.charts);
  },

  renderCharts(charts) {
    if (!charts) return;

    // Chart 1: Memory by Type (Doughnut)
    const ctxType = document.getElementById('chartMemByType');
    if (ctxType) {
      if (chartMemType) chartMemType.destroy();
      const byType = charts.by_type || { labels: [], data: [] };
      chartMemType = new Chart(ctxType, {
        type: 'doughnut',
        data: {
          labels: byType.labels.length ? byType.labels : ['Empty'],
          datasets: [{
            data: byType.data.length ? byType.data : [1],
            backgroundColor: ['#3b82f6', '#8b5cf6', '#ec4899', '#10b981', '#f59e0b', '#06b6d4'],
            borderWidth: 1,
            borderColor: '#1e293b'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { position: 'bottom', labels: { color: '#94a3b8', font: { size: 11 } } },
            tooltip: { callbacks: { label: (ctx) => ` ${ctx.label}: ${ctx.raw} Bytes` } }
          }
        }
      });
    }

    // Chart 2: Memory by Variable (Horizontal Bar)
    const ctxVar = document.getElementById('chartMemByVar');
    if (ctxVar) {
      if (chartMemVar) chartMemVar.destroy();
      const byVar = charts.by_variable || { labels: [], data: [], is_used: [] };
      const colors = (byVar.is_used || []).map(u => u ? '#3b82f6' : '#ef4444');
      chartMemVar = new Chart(ctxVar, {
        type: 'bar',
        data: {
          labels: byVar.labels,
          datasets: [{
            label: 'Allocated (Bytes)',
            data: byVar.data,
            backgroundColor: colors,
            borderRadius: 4
          }]
        },
        options: {
          indexAxis: 'y',
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            x: { grid: { color: '#243048' }, ticks: { color: '#94a3b8' } },
            y: { grid: { display: false }, ticks: { color: '#e2e8f0' } }
          },
          plugins: {
            legend: { display: false },
            tooltip: { callbacks: { label: (ctx) => ` Size: ${ctx.raw} Bytes` } }
          }
        }
      });
    }

    // Chart 3: Memory Before vs After Comparison
    const ctxComp = document.getElementById('chartMemComparison');
    if (ctxComp) {
      if (chartMemComparison) chartMemComparison.destroy();
      const comp = charts.comparison || { labels: ['Original', 'Optimized'], data: [0, 0] };
      chartMemComparison = new Chart(ctxComp, {
        type: 'bar',
        data: {
          labels: comp.labels,
          datasets: [{
            label: 'Total Memory (Bytes)',
            data: comp.data,
            backgroundColor: ['#f43f5e', '#10b981'],
            borderRadius: 6
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            x: { grid: { display: false }, ticks: { color: '#e2e8f0', font: { weight: 'bold' } } },
            y: { grid: { color: '#243048' }, ticks: { color: '#94a3b8' } }
          },
          plugins: {
            legend: { display: false },
            tooltip: { callbacks: { label: (ctx) => ` Memory: ${ctx.raw} Bytes` } }
          }
        }
      });
    }
  }
};
