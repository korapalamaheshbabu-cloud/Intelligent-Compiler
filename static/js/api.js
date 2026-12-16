/**
 * API Client for Intelligent Compiler Backend
 */
const API = {
  async getDashboardStats() {
    const res = await fetch('/api/dashboard/stats');
    if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
    return await res.json();
  },

  async getPresets() {
    const res = await fetch('/api/presets');
    if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
    return await res.json();
  },

  async uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch('/api/upload', {
      method: 'POST',
      body: formData
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.message || 'File upload failed');
    }
    return await res.json();
  },

  async analyzeSyntax(code, language) {
    const res = await fetch('/api/syntax', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code, language })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.message || 'Syntax analysis failed');
    }
    return await res.json();
  },

  async analyzeMemory(code, language) {
    const res = await fetch('/api/memory', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code, language })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.message || 'Memory analysis failed');
    }
    return await res.json();
  },

  async optimizeCode(code, language) {
    const res = await fetch('/api/optimize', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code, language })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.message || 'Code optimization failed');
    }
    return await res.json();
  },

  async runProgram(code, language) {
    const res = await fetch('/api/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code, language })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.message || 'Program run failed');
    }
    return await res.json();
  },

  async benchmark(origCode, optCode, language, runs = 2) {
    const res = await fetch('/api/benchmark', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        original_code: origCode,
        optimized_code: optCode,
        language,
        runs
      })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.message || 'Benchmark failed');
    }
    return await res.json();
  },

  async runFullAnalysis(code, language, title = "Intelligent Compilation Run") {
    const res = await fetch('/api/full-analysis', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        code,
        language,
        title,
        run_benchmarks: true
      })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.message || 'Full pipeline execution failed');
    }
    return await res.json();
  },

  async getHistoryItem(recordId) {
    const res = await fetch(`/api/history/${recordId}`);
    if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
    return await res.json();
  },

  async clearHistory() {
    const res = await fetch('/api/history/clear', { method: 'POST' });
    if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
    return await res.json();
  },

  getPdfUrl(recordId) {
    return `/api/report/pdf/${recordId}`;
  }
};
