import os
import sqlite3
import json
import datetime

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'compiler_database.sqlite'))

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Table for storing code analysis and performance history
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS analysis_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        project_title TEXT,
        language TEXT NOT NULL,
        original_code TEXT NOT NULL,
        optimized_code TEXT,
        loc_before INTEGER DEFAULT 0,
        loc_after INTEGER DEFAULT 0,
        syntax_errors_count INTEGER DEFAULT 0,
        tokens_count INTEGER DEFAULT 0,
        memory_allocated_before INTEGER DEFAULT 0,
        memory_allocated_after INTEGER DEFAULT 0,
        memory_saved_bytes INTEGER DEFAULT 0,
        exec_time_orig REAL DEFAULT 0.0,
        exec_time_opt REAL DEFAULT 0.0,
        time_reduction_pct REAL DEFAULT 0.0,
        speedup_factor REAL DEFAULT 1.0,
        peak_mem_orig REAL DEFAULT 0.0,
        peak_mem_opt REAL DEFAULT 0.0,
        optimizations_count INTEGER DEFAULT 0,
        analysis_json TEXT
    )
    ''')
    
    conn.commit()
    conn.close()

def save_analysis_record(data: dict) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
    INSERT INTO analysis_history (
        timestamp, project_title, language, original_code, optimized_code,
        loc_before, loc_after, syntax_errors_count, tokens_count,
        memory_allocated_before, memory_allocated_after, memory_saved_bytes,
        exec_time_orig, exec_time_opt, time_reduction_pct, speedup_factor,
        peak_mem_orig, peak_mem_opt, optimizations_count, analysis_json
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        now,
        data.get("project_title", "Analysis Run"),
        data.get("language", "c"),
        data.get("original_code", ""),
        data.get("optimized_code", ""),
        data.get("loc_before", 0),
        data.get("loc_after", 0),
        data.get("syntax_errors_count", 0),
        data.get("tokens_count", 0),
        data.get("memory_allocated_before", 0),
        data.get("memory_allocated_after", 0),
        data.get("memory_saved_bytes", 0),
        data.get("exec_time_orig", 0.0),
        data.get("exec_time_opt", 0.0),
        data.get("time_reduction_pct", 0.0),
        data.get("speedup_factor", 1.0),
        data.get("peak_mem_orig", 0.0),
        data.get("peak_mem_opt", 0.0),
        data.get("optimizations_count", 0),
        json.dumps(data)
    ))
    
    conn.commit()
    record_id = cursor.lastrowid
    conn.close()
    return record_id

def get_dashboard_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) AS total FROM analysis_history')
    total_analyzed = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) AS opt_count FROM analysis_history WHERE optimizations_count > 0')
    successful_opts = cursor.fetchone()['opt_count']
    
    cursor.execute('SELECT SUM(syntax_errors_count) AS err_sum FROM analysis_history')
    row = cursor.fetchone()
    total_errors = row['err_sum'] if row['err_sum'] is not None else 0
    
    cursor.execute('SELECT SUM(memory_saved_bytes) AS mem_sum FROM analysis_history')
    row = cursor.fetchone()
    total_memory_saved = row['mem_sum'] if row['mem_sum'] is not None else 0
    
    cursor.execute('SELECT AVG(speedup_factor) AS avg_speedup FROM analysis_history WHERE speedup_factor > 1.0')
    row = cursor.fetchone()
    avg_speedup = round(row['avg_speedup'], 2) if row['avg_speedup'] is not None else 1.0
    
    # Recent 10 analyses
    cursor.execute('''
    SELECT id, timestamp, language, loc_before, loc_after, memory_saved_bytes,
           speedup_factor, optimizations_count, syntax_errors_count
    FROM analysis_history ORDER BY id DESC LIMIT 10
    ''')
    recent_history = [dict(r) for r in cursor.fetchall()]
    
    conn.close()
    
    return {
        "total_analyzed": total_analyzed,
        "successful_optimizations": successful_opts,
        "total_errors_detected": total_errors,
        "total_memory_saved_bytes": total_memory_saved,
        "avg_speedup": avg_speedup,
        "recent_history": recent_history
    }

def get_analysis_by_id(record_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM analysis_history WHERE id = ?', (record_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
    d = dict(row)
    if d.get("analysis_json"):
        try:
            d["full_data"] = json.loads(d["analysis_json"])
        except Exception:
            d["full_data"] = None
    return d

def clear_all_history():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM analysis_history')
    conn.commit()
    conn.close()
    return True
