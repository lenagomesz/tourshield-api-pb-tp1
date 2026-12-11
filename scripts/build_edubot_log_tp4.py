"""Generate the peer-target addendum from recorded, sanitized, authorized observations."""
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'pentest/evidencias/edubot'


def main():
    records=json.loads((OUT/'authorized_http.json').read_text(encoding='utf-8'))
    summary=json.loads((OUT/'authorized_summary.json').read_text(encoding='utf-8'))
    tool=json.loads((OUT/'jwt_tool_results.json').read_text(encoding='utf-8'))
    probe=json.loads((OUT/'documentation_probe.json').read_text(encoding='utf-8'))
    assert summary['requests_recorded']==len(records)==21
    original=json.loads((ROOT/'tmp/edubot/openapi.json').read_text(encoding='utf-8'))
    safe=re.sub(r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*','[EXEMPLO_JWT_OMITIDO]',json.dumps(original,indent=2,ensure_ascii=False))
    (OUT/'openapi_documental.json').write_text(safe,encoding='utf-8',newline='\n')
    lines=['# Parte B - EduBot Analytics: avaliação acadêmica autorizada',
           '**Helena Gomes e Maria Paula | 23/11/2026**',
           '## B.1. Alvo, autorização e separação das evidências',
           'Alvo: https://edubot-analytics.onrender.com/. Contatos declarados no Swagger: Patricia Dias Rodrigues e Maitê Silva. A mensagem recebida disponibiliza duas contas para testes da dupla. Escopo e trecho de autorização sem credenciais: [edubot_escopo.md](edubot_escopo.md).',
           'Este adendo registra testes reais no EduBot, distintos das 44 verificações locais do TourShield da Parte A. Os 85 testes pytest validam o nosso código, não a implementação interna do EduBot. Nenhuma conclusão local foi atribuída ao alvo adversário.',
           f'Foram registradas **{len(records)} requisições HTTPS** nesta rodada. Duas solicitações fictícias foram criadas (IDs 6 e 7). Não houve acesso a dados fora das duas contas de teste nem ação acadêmica real. Credenciais e tokens foram omitidos.',
           f'Janela observada (UTC): {summary["start_utc"]} a {summary["end_utc"]}. Requisições seriadas com intervalo mínimo de 1,05 s. Nenhum 429 foi observado nesta rodada; o limite máximo não foi exercitado.',
           '## B.2. Reconhecimento documental e disponibilidade',
           'GET /openapi.json retornou 200 na segunda tentativa; a primeira leitura excedeu 75 s. A colega já havia informado a hibernação do Render. Sem atribuir causa técnica não observada, essa espera foi tratada como limite de disponibilidade, não como falha de segurança.',
           '| Método | Rota documentada | Acesso declarado |','|---|---|---|',
           '| GET | /health | Público |','| POST | /auth/token | Credenciais por formulário |',
           '| POST | /predict | Bearer JWT; cria solicitação da conta |',
           '| GET | /solicitacoes/{solicitacao_id} | JWT e ownership |',
           '',
           'Versão declarada: EduBot Analytics API 0.3.0. A existência dessas quatro operações foi obtida por leitura do contrato, não por descoberta ativa com wordlist. Os headers capturados estão em authorized_http.json: um header Server do proxy/edge não comprova a tecnologia de cada componente de backend.',
           '**Kiterunner, Nmap e Gobuster: não executados; evidência dessas ferramentas permanece pendente.** A autorização do hostname da API não foi estendida aos IPs compartilhados do Render. Se a rubrica exigir varredura de serviços, obter um ambiente isolado ou escopo específico antes de executá-la. Não transformar leitura OpenAPI em saída fictícia de scanner.',
           'Evidências: evidencias/edubot/documentation_probe.json e openapi_documental.json. O snapshot público omite o exemplo de JWT do schema; não é token capturado.',
           '## B.3. JWT attacks com jwt_tool e resultados',
           f'Os dois logins de teste retornaram 200. O token observado declara **{tool["observed_token"]["alg"]}** e duração exp-iat de {tool["observed_token"]["declared_lifetime_seconds"]} s. Decodificar o header/claims não verifica a assinatura; a sessão válida foi confirmada ao ler a própria solicitação com 200.',
           '| Caso | Método | Resultado real e limite |','|---|---|---|',
           '| None Attack | jwt_tool -X a gerou a variante offline; HTTPX a apresentou no GET da própria fixture | 401; a variante sem assinatura não acessou o recurso protegido |',
           '| Assinatura alterada | Um byte do segmento de assinatura foi modificado, preservando claims | 401; o controle original retorna 200 |',
           '| Token ausente/malformado | GET da própria fixture sem Bearer e com valor inválido | 401 em ambos |',
           '| Header com HS384 | Alteração de alg sem reassinar | 401; não isola verificação de algoritmo de falha de assinatura |',
           '| Crack HS256 | jwt_tool -C -d com seis candidatos, somente offline | Não encontrou chave na lista; não demonstra entropia adequada ou impossibilidade de cracking |',
           '| Algorithm Confusion RS256 para HS256 | Pré-condição não atendida no fluxo observado | Não executado/não aplicável: token nativo HS256, sem fluxo RSA/chave pública recebida |',
           '| Validade temporal de token expirado | Exigiria um token legítimo após expiração | Pendente; adulterar exp invalidaria assinatura e não isolaria expiração |',
           '',
           f'Tempos medidos, sem bootstrap de configuração: geração none {tool["jwt_none_tool"]["elapsed_seconds"]:.4f} s; cracking da lista {tool["jwt_dictionary_tool"]["elapsed_seconds"]:.4f} s. O código de saída 1 usado pelo upstream nesses modos não foi tratado isoladamente como falha: foram conferidos o token gerado e a mensagem efetiva de término da lista.',
           'jwt_tool executado: versão 2.3.0, revisão e SHA-256 em jwt_tool_results.json. Somente geração/cracking offline no jwt_tool; a requisição à API foi enviada pelo harness HTTPX. Flags e stdout sanitizado: jwt_none_tool.txt e jwt_dictionary_tool.txt. Configuração/chaves temporárias do utilitário foram descartadas.',
           '## B.4. Autorização: BOLA, BFLA e IDOR',
           'POST /predict criou ID 6 com a conta A e ID 7 com B, ambos HTTP 200. Cada conta leu o próprio recurso com 200. Mantendo o mesmo ID e trocando somente a conta, A→7 e B→6 retornaram 404. Os corpos negativos não retornaram a mensagem da outra fixture. Não foi observado acesso cruzado nesses casos.',
           'IDs inteiros não demonstram BOLA por si só: o controle é a checagem de propriedade. Os dois IDs pertencem às contas autorizadas. Esse teste A-B/IDOR foi executado por HTTPX, **não por Burp Intruder**; a evidência da ferramenta da rubrica continua pendente.',
           '**BFLA: inconclusivo/pendente.** O contrato recebido não contém função administrativa e não foi fornecida conta privilegiada para controle positivo. Não foi inventada uma rota administrativa nem considerado um 404 de rota inexistente como proteção de função.',
           '## B.5. Validação de parâmetros e fuzzing limitado',
           'Foram enviados quatro corpos de /predict com Bearer válido: mensagem em branco, tipo numérico, owner extra e texto com 2.001 caracteres (limite documentado 2.000). Todos retornaram 422. ID zero, ID textual e JSON truncado também retornaram 422. Os payloads completos e os corpos efetivamente recebidos constam na evidência JSON.',
           'Isso é um conjunto pequeno e explícito de validações por script, não fuzzing amplo, Burp Intruder ou Wfuzz. Nenhuma saída dessas ferramentas foi simulada. Tampouco foi realizada exploração de SQL injection: permanece pendente e não pode ser inferida da rejeição de campos.',
           '## B.6. Registro de requisições e respostas']
    for row in records:
        body=json.dumps(row['request'],ensure_ascii=False)
        if len(body)>350:body=body[:200]+f' ... [entrada abreviada; JSON completo na evidência; {len(body)} caracteres serializados]'
        lines += [f'### {row["id"]}',f'`{row["method"]} {row["path"]}` → **HTTP {row["http_status"]}**.',
                  '**Entrada:** `'+body+'`.',
                  '**Resposta observada:** `'+json.dumps(row['response'],ensure_ascii=False)+'`.',
                  f'Autenticação: {row["authorization"]}. Tempo de requisição: {row["elapsed_seconds"]:.3f} s.']
        if row.get('interpretation'):lines.append('Interpretação: '+row['interpretation'])
    lines += ['## B.7. Avaliação preliminar e pendências',
           'Os casos exercitados não evidenciaram bypass de autenticação, acesso cruzado entre as duas fixtures ou aceitação das entradas inválidas testadas. Isso não é certificação de segurança nem prova de implementação interna: só foram observadas respostas externas limitadas. O segredo não foi encontrado na lista curta; sua robustez não foi medida.',
           '**Hipóteses fundamentadas para a próxima fase (não são vulnerabilidades confirmadas):**',
           '- H1: o token observado contém exp, iat e sub, sem iss/aud. Se chaves fossem compartilhadas por contextos e faltasse verificação de emissor/audiência, poderia existir reutilização indevida. A ausência desses claims, isoladamente, não comprova essa condição; solicitar revisão do código de verificação e testar somente fixtures de contextos acordados.',
           '- H2: exp-iat é 1.800 s, mas não foi apresentado um token legítimo já expirado. A hipótese de aceitação após exp continua sem evidência. Em nova janela autorizada, aguardar a expiração de uma sessão própria ou usar instância isolada com TTL reduzido; adulterar exp sem a chave não isola a verificação temporal.',
           '- H3: o ownership funcionou para os dois IDs criados, mas somente as rotas publicadas foram inventariadas. Versões/rotas não documentadas poderiam aplicar regras diferentes. A próxima fase deve começar por revisão de código/contrato e descoberta limitada em ambiente aprovado; não extrapolar aos IPs compartilhados do Render.',
           '- H4: os limites por IP são declarados pela documentação; sua aplicação em proxy e múltiplos processos não foi medida. Rever a configuração de origem do IP e compartilhamento do contador com as responsáveis, sem produzir carga no serviço gratuito.',
           '| Item da rubrica | Situação atual |','|---|---|',
           '| Alvo e autorização escrita | Recebidos; escopo delimitado e credenciais omitidas |',
           '| JWT none com jwt_tool | Executado, resposta 401 no próprio recurso |',
           '| Crack HS256 com jwt_tool | Executado offline com seis candidatos, sem correspondência |',
           '| Algorithm Confusion RS256/HS256 | Não aplicável ao fluxo HS256 observado; não executado |',
           '| Kiterunner, Nmap e Gobuster | Pendentes; somente inventário documental foi obtido |',
           '| BOLA/IDOR A-B | Executado sobre IDs 6/7, respostas cruzadas 404 |',
           '| BFLA | Pendente de função administrativa e controle positivo no escopo |',
           '| Burp Intruder / Wfuzz | Não executados; validações HTTPX não os substituem como evidência nominal |',
           '| SQL injection e validade temporal de token expirado | Não executados; permanecem pendentes |',
           '| Limpeza das fixtures | IDs 6 e 7 informados no escopo; sem DELETE documentado |',
           '',
           '## B.8. Reprodução e proteção de credenciais',
           'Instalar requirements-security.txt para o utilitário JWT. O script verify_edubot_authorized.py lê somente as variáveis EDUBOT_USER_A, EDUBOT_PASSWORD_A, EDUBOT_USER_B e EDUBOT_PASSWORD_B. O operador pode carregá-las de tmp/edubot/.env (ignorado pelo Git). O script exige confirmação explícita de fixtures autorizadas; .env.example contém apenas nomes vazios, sem valores reais.',
           'Uma nova execução pode criar outras duas solicitações fictícias. Portanto, só repetir na janela acordada e após conferir o contrato/contas. Não há repetição automática de senha, varredura de infraestrutura ou seguimento de redirects. Não colocar credenciais em argumentos de shell, issues, commits, PDF ou ZIP.',
           'Evidências originais sanitizadas desta rodada: authorized_http.json, authorized_summary.json, jwt_tool_results.json, saídas .txt e documentation_probe.json. Os hashes dos arquivos publicados estão em SHA256SUMS.txt.']
    document=re.sub(r'(?m)^(\|.*\|)\n\n(?=\|)',r'\1\n','\n\n'.join(lines))
    (ROOT/'pentest/edubot_resultados.md').write_text(document+'\n',encoding='utf-8',newline='\n')
    files=sorted(p for p in OUT.iterdir() if p.is_file() and p.name!='SHA256SUMS.txt')
    (OUT/'SHA256SUMS.txt').write_text('\n'.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name for p in files)+'\n',encoding='utf-8',newline='\n')
    print('Adendo EduBot gerado a partir de 21 respostas HTTPS; credenciais omitidas.')


if __name__=='__main__':main()
