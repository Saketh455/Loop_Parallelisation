import http.client
import json
import pathlib
import uuid

file_path = pathlib.Path('..') / 'test-files' / 'safe_loop.f90'
with open(file_path, 'rb') as f:
    data = f.read()

boundary = '----WebKitFormBoundary' + uuid.uuid4().hex
lines = [
    f'--{boundary}',
    f'Content-Disposition: form-data; name="file"; filename="{file_path.name}"',
    'Content-Type: application/octet-stream',
    '',
]
body = '\r\n'.join(lines).encode('utf-8') + b'\r\n' + data + b'\r\n' + f'--{boundary}--\r\n'.encode('utf-8')
conn = http.client.HTTPConnection('127.0.0.1', 8000, timeout=30)
conn.request('POST', '/api/upload', body, {'Content-Type': f'multipart/form-data; boundary={boundary}'})
resp = conn.getresponse()
upload_body = resp.read().decode()
print('upload', resp.status, resp.reason)
print(upload_body)
if resp.status != 200:
    raise SystemExit('Upload failed')
info = json.loads(upload_body)
file_id = info['fileId']
conn.request('POST', f'/api/analyze/{file_id}', '')
resp2 = conn.getresponse()
analyze_body = resp2.read().decode()
print('analyze', resp2.status, resp2.reason)
print(analyze_body[:4000])
