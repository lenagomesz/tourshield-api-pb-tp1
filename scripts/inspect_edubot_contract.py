"""Single public-documentation read on the explicitly supplied academic target."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import time
import httpx

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'pentest/evidencias/edubot'
URL='https://edubot-analytics.onrender.com/openapi.json'


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    started=time.perf_counter()
    record={'date_utc':datetime.now(timezone.utc).isoformat(),'method':'GET','url':URL,
            'authentication':'ausente; consulta pública de documentação',
            'previous_attempt':'Leitura pública HTTPX: ReadTimeout com read timeout de 75 segundos; sem status HTTP recebido.',
            'scope':'Somente leitura pública; nenhuma credencial enviada ou teste autenticado executado.'}
    try:
        with httpx.Client(timeout=httpx.Timeout(60,connect=15),follow_redirects=False,trust_env=False) as client:
            response=client.get(URL)
        record['http_status']=response.status_code
        record['body_bytes']=len(response.content)
        record['body_sha256']=hashlib.sha256(response.content).hexdigest()
        record['result']='Resposta HTTP recebida; verificar validade do contrato'
        if response.status_code==200:
            try:
                spec=response.json()
                if isinstance(spec,dict) and 'paths' in spec and 'openapi' in spec:
                    private=ROOT/'tmp/edubot'
                    private.mkdir(parents=True,exist_ok=True)
                    (private/'openapi.json').write_text(json.dumps(spec,indent=2,ensure_ascii=False),encoding='utf-8',newline='\n')
                    record['result']='Contrato OpenAPI obtido; cópia privada para revisão antes de publicação'
                    record['operations']=[{'method':m.upper(),'path':p} for p,item in spec['paths'].items()
                                          for m in item if m in {'get','post','put','delete','patch'}]
                else:record['result']='HTTP 200 sem estrutura OpenAPI reconhecida'
            except ValueError:record['result']='HTTP 200 com conteúdo não JSON'
    except httpx.HTTPError as exc:
        record.update(http_status=None,result='Não foi possível obter o contrato nesta tentativa',
                      error_type=type(exc).__name__)
    record['elapsed_seconds']=round(time.perf_counter()-started,3)
    (OUT/'documentation_probe.json').write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding='utf-8',newline='\n')
    print(json.dumps(record,indent=2,ensure_ascii=False))


if __name__=='__main__':main()
