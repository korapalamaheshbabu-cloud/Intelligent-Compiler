let chartBenchTime = null;
let chartBenchMem = null;

const BenchmarkView = {
  render(benchData) {
    if (!benchData) return;

    const orig = benchData.original || {};
    const opt = benchData.optimized || {};
    const imp = benchData.improvements || {};

    // 1. Metric cards
    const setVal = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    setVal('benchSpeedupFactor', `${imp.speedup_factor || 1.0}x`);
    setVal('benchTimeGain', `${imp.time_reduction_pct || 0}%`);
    setVal('benchMemGain', `${imp.memory_reduction_pct || 0}%`);
    setVal('benchExecDelta', `${orig.avg_time_ms || 0} ms ➔ ${opt.avg_time_ms || 0} ms`);

    // 2. Program Outputs
    const origOut = document.getElementById('benchOrigOutput');
    const optOut = document.getElementById('benchOptOutput');
    if (origOut) origOut.textContent = orig.stdout || orig.stderr || 'No output produced';
    if (optOut) optOut.textContent = opt.stdout || opt.stderr || 'No output produced';

    // 3. Render Comparative Charts
    const charts = benchData.charts || {};
    
    // Chart 1: Execution Time
    const ctxTime = document.getElementById('chartBenchTime');
    if (ctxTime && charts.execution_time) {
      if (chartBenchTime) chartBenchTime.destroy();
      chartBenchTime = new Chart(ctxTime, {
        type: 'bar',
        data: {
          labels: ['Original Code', 'Optimized Code'],
          datasets: [{
            label: 'Execution Time (ms)',
            data: charts.execution_time.data,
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
            tooltip: { callbacks: { label: (ctx) => ` Runtime: ${ctx.raw} ms` } }
          }
        }
      });
    }

    // Chart 2: Peak Memory Usage
    const ctxMem = document.getElementById('chartBenchMem');
    if (ctxMem && charts.memory_usage) {
      if (chartBenchMem) chartBenchMem.destroy();
      chartBenchMem = new Chart(ctxMem, {
        type: 'bar',
        data: {
          labels: ['Original Code', 'Optimized Code'],
          datasets: [{
            label: 'Peak RSS Memory (KB)',
            data: charts.memory_usage.data,
            backgroundColor: ['#f59e0b', '#3b82f6'],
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
            tooltip: { callbacks: { label: (ctx) => ` Peak RSS: ${ctx.raw} KB` } }
          }
        }
      });
    }
  }
};
