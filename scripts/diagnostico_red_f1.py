"""Diagnóstico sin modificar configuración. Ejecutar con etiqueta sandbox o exterior."""
import json
import socket
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

root = Path(__file__).resolve().parents[2]
result = {'fecha_utc': datetime.now(timezone.utc).isoformat(), 'contexto': sys.argv[1], 'dns': {}}
for host in ['github.com', 'www.inegi.org.mx', 'glihtdata.gsfc.nasa.gov']:
    try:
        result['dns'][host] = sorted({x[4][0] for x in socket.getaddrinfo(host, 443)})
    except OSError as e:
        result['dns'][host] = {'error': str(e)}
try:
    with socket.create_connection(('1.1.1.1', 443), timeout=5):
        result['tcp_ip_directa'] = 'OK'
except OSError as e:
    result['tcp_ip_directa'] = str(e)
try:
    with urllib.request.urlopen('https://api.github.com/repos/Audileleach/Water_situation_Sources', timeout=15) as r:
        result['https_github'] = r.status
except Exception as e:
    result['https_github'] = str(e)
path = root / 'laboratorio_local/logs' / ('diagnostico_red_' + sys.argv[1] + '.json')
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
