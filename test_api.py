import os
import sys
import json

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from app import app

def test_flask_endpoints():
    print("==================================================")
    print("TESTING FLASK REST API ENDPOINTS")
    print("==================================================")
    
    client = app.test_client()
    
    # 1. GET /
    res = client.get('/')
    assert res.status_code == 200, f"GET / failed: {res.status_code}"
    assert b"IntelliCompiler" in res.data, "index.html missing brand title"
    print(" GET / -> 200 OK (HTML loaded)")

    # 2. GET /api/presets
    res = client.get('/api/presets')
    assert res.status_code == 200
    data = res.get_json()
    assert 'c' in data['presets']
    print(" GET /api/presets -> 200 OK")

    # 3. GET /api/dashboard/stats
    res = client.get('/api/dashboard/stats')
    assert res.status_code == 200
    stats = res.get_json()['stats']
    print(f" GET /api/dashboard/stats -> 200 OK (Total Analyzed: {stats['total_analyzed']})")

    # 4. POST /api/syntax
    c_code = '#include <stdio.h>\nint main() {\n    int a = 10\n    return 0;\n}'
    res = client.post('/api/syntax', json={'code': c_code, 'language': 'c'})
    assert res.status_code == 200
    s_data = res.get_json()
    assert s_data['error_count'] > 0
    print(f" POST /api/syntax -> 200 OK (Detected {s_data['error_count']} errors, {s_data['token_summary']['total_tokens']} tokens)")

    # 5. POST /api/memory
    valid_c = 'int main() { int arr[500]; int x = 10; return 0; }'
    res = client.post('/api/memory', json={'code': valid_c, 'language': 'c'})
    assert res.status_code == 200
    m_data = res.get_json()['memory']
    assert m_data['total_allocated_bytes'] > 0
    print(f" POST /api/memory -> 200 OK (Allocated: {m_data['total_allocated_bytes']} B)")

    # 6. POST /api/optimize
    opt_c = 'int main() { int arr[500]; int sec = 60 * 60; return 0; int dead = 1; }'
    res = client.post('/api/optimize', json={'code': opt_c, 'language': 'c'})
    assert res.status_code == 200
    o_data = res.get_json()['optimization']
    assert o_data['optimizations_count'] > 0
    print(f" POST /api/optimize -> 200 OK (Applied {o_data['optimizations_count']} optimizations)")

    # 7. POST /api/full-analysis
    res = client.post('/api/full-analysis', json={
        'code': '#include <stdio.h>\nint main() { int unused_val = 5; int x = 2 * 10; printf("Val: %d\\n", x); return 0; }',
        'language': 'c',
        'title': 'API Test Run',
        'run_benchmarks': True
    })
    assert res.status_code == 200
    full_data = res.get_json()
    assert 'id' in full_data
    rec_id = full_data['id']
    print(f" POST /api/full-analysis -> 200 OK (Created Record #{rec_id})")

    # 8. GET /api/report/pdf/<id>
    res = client.get(f'/api/report/pdf/{rec_id}')
    assert res.status_code == 200
    assert res.content_type == 'application/pdf'
    assert len(res.data) > 1000
    print(f" GET /api/report/pdf/{rec_id} -> 200 OK (Downloaded PDF, size: {len(res.data)} bytes)")

    print("\n==================================================")
    print("ALL API ENDPOINTS FUNCTIONING 100% CORRECTLY!")
    print("==================================================")

if __name__ == '__main__':
    test_flask_endpoints()
