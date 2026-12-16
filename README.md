# TourShield API - Turismo e Reservas | PB TP1-TP5

**Helena Gomes e Maria Paula**

**Repositório (entrega final, TP1 a TP5):** https://github.com/lenagomesz/tourshield-api-pb-tp1
(branch `tp4-classifier-agent`: https://github.com/lenagomesz/tourshield-api-pb-tp1/tree/tp4-classifier-agent)

PDFs de cada etapa em `output/pdf/`: `Helena_Gomes_PB_TP1.PDF`, `Helena_Gomes_PB_TP2.PDF`,
`Helena_Gomes_PB_TP3.PDF`, `helena_gomes_PB_TP4.PDF`, `Helena_Gomes_e_Maria_Paula_PB_TP5.PDF`.

## Entrega atual: aplicação, testes e avaliação defensiva local

Continuação direta dos TP1-TP3. Mantidos dataset, splits, arquitetura modular,
autenticação, reservas e notebooks anteriores. A API v0.4.0 acrescenta `/classify`
com TF-IDF + LogisticRegression serializado; `/predict` conserva o contrato legado.
O escopo inclui desenvolvimento, integração, testes funcionais e complemento defensivo
baseado no código e na própria API local. Não houve testes contra sistemas externos.

### Complemento defensivo - Helena Gomes e Maria Paula

- [Log parcial](pentest/log_parcial.md): metodologia, resultados, riscos e pendências dos sete controles.
- [Requisições/respostas reais](pentest/evidencias/defensiva_tp4/http_results.json).
- [Inventário de rotas](pentest/evidencias/defensiva_tp4/route_inventory.json).
- [Resumo e hashes de código](pentest/evidencias/defensiva_tp4/summary.json).
- [Testes adicionais](tests/test_defensive_tp4.py) e [JUnit atual](reports/tests_defensive_tp4.xml).

Resultado atual: **44 verificações HTTP locais aprovadas; 85 testes pytest aprovados**
na suíte completa, zero falhas/erros. Foram confirmados os casos de validação JWT,
conta ativa, isolamento A/B, allowlist administrativa, parâmetros e respostas HTTP.
O contrato contém sete operações, além de documentação/OpenAPI e arquivos estáticos.
Os resultados são limitados aos casos documentados; riscos residuais e atividades
pendentes constam no log. As evidências da avaliação estão isoladas no diretório
defensiva_tp4 e não reutilizam resultados de atividades anteriores.

```powershell
python -m scripts.evaluate_defensive_tp4
pytest tests/ -v --junitxml=reports/tests_defensive_tp4.xml
python -m scripts.build_defensive_log_tp4
python -m scripts.build_report_tp4
```

O harness usa loopback e restaura as variáveis de configuração; não modifica o banco
persistente ou .env. Segredos e tokens são descartados e não aparecem no JSON publicado.
Readiness do modelo, revogação individual de JWT, quotas em /classify e verificação
de TLS/proxy/implantação permanecem pendentes. Scanners e alvos externos não fizeram
parte deste complemento.

- [Notebook executado](eda/classification_tp4.ipynb) e [fonte](eda/classification_tp4.py).
- [Pipeline joblib](models/intent_classifier.joblib) e [manifesto](models/manifest.json).
- [Código do agente](app/agent.py) e [demonstração executável](scripts/demo_agent_tp4.py).
- [Conversa de três turnos](reports/tp4/agent_conversation.md).
- [Exemplos HTTP executados](reports/tp4/functional_api.json).
- [Métricas](reports/tp4/metrics.csv), [testes XML](reports/tests_tp4.xml).
- [Implementação e reprodução](docs/implementation_tp4.md).
- [Matriz de verificação do escopo](docs/verification_tp4.md).
- [Relatório final](output/pdf/helena_gomes_PB_TP4.PDF).

Resultados: acurácia 93,67%, macro-F1 0,9356 e ROC-AUC OvR macro 0,9981;
Dummy majoritária: 5%, 0,0048 e 0,5000. Grid de nove combinações: min_df={1,2,3}
e C={0.1,1,10}; melhores valores min_df=1 e C=10. Refit em treino+validação após
seleção; teste preservado. Mensagens em inglês; não validado em português ou out-of-scope.

```powershell
python -m pip install -r requirements-lock.txt
# Reutilize seu .env existente; não o sobrescreva.
uvicorn main:app --reload --no-proxy-headers --no-server-header
```

Para instalação inicial, siga a seção Instalação abaixo. O modelo já está presente
em models/ e é carregado/verificado no lifespan de inicialização. Se estiver ausente
ou inválido, as rotas legadas continuam disponíveis e /classify retorna 503.

```powershell
# Reproduzir treinamento/notebook e demonstrações sem LLM remoto:
python -m scripts.build_classification_notebook
python -m scripts.demo_classify_tp4
python -m scripts.demo_agent_tp4
pytest tests/ -v --junitxml=reports/tests_tp4.xml
```

As demonstrações criam banco, contas e segredo descartáveis em tmp/, servem a própria
API em porta loopback escolhida pelo sistema e restauram as variáveis ao encerrar.
Não alteram o banco existente ou .env. A demonstração usa **Agent, Runner.run e
function_tool reais**, com HTTP e inferência reais; apenas a geração/orquestração
textual do modelo é simulada por DemonstrationModel determinístico. Não equivale
a uma execução com modelo OpenAI hospedado, pois não há chave configurada.

Para usar o modo remoto, configure `OPENAI_API_KEY` e `OPENAI_MODEL` no .env (nomes
sem valores em .env.example); execute a API e depois:

```powershell
python -m app.agent --username helena --api-url http://127.0.0.1:8000
```

A senha da API é solicitada sem eco; o JWT fica só no contexto da ferramenta. O
histórico da conversa permanece em memória, tracing está desativado e os textos
enviados ao modelo remoto obedecem à configuração escolhida pelo operador.
O modo remoto foi implementado, mas não validado com credenciais nesta entrega.

Contrato novo: `POST /classify`, Bearer obrigatório, body `{"text":"book a hotel"}`.
Retorno: `intent`, `probability` entre 0 e 1 e `model_version`. Respostas: 401 para
sessão ausente/inválida; 422 para texto vazio, tipo inválido, >4.000 caracteres ou
campos extras; 503 para modelo indisponível. Não retorna o texto ou o token.

## Histórico preservado dos TP1-TP3

O conteúdo abaixo registra o estado anterior ao classificador TP4; referências a
placeholder e ausência de agente nessa seção pertencem à entrega histórica TP3.

Atendimento turístico com EDA completa e API FastAPI autenticada, agora com SQLModel,
ownership, headers, CORS e rate limiting. Foco: fraude de benefícios e geolocalização.
Não há modelo de ML nem agente; /predict é placeholder e as reservas são recursos locais
de demonstração, sem efetuar compra ou conceder benefícios.

Repositório: https://github.com/lenagomesz/tourshield-api-pb-tp1 (continuação dos TP1/TP2).

## Entrega TP3 - consolidação e transição para T2

- [Notebook de regressão](eda/regression_tp3.ipynb) e [fonte executável](eda/regression_tp3.py):
  baseline, regressão simples e múltipla, Pipeline, R²/RMSE e resíduos/Q-Q.
- [Relatório de regressão](reports/tp3/regression_report.md).
- [Pergunta de classificação e 20 classes](docs/classification_question_tp3.md).
- [Plano técnico T2](docs/t2_plan_tp3.md): TF-IDF + regressão logística e protocolo de avaliação.
- [Auditoria final/checklist](docs/audit_final_tp3.md), [ZAP JSON](reports/zap_tp3/zap-report.json),
  [findings](reports/zap_tp3/findings.md).
- [Workflow CI](.github/workflows/security-tests.yml), [execução e proteção da main](reports/tp3/ci_evidence.json).
- [PDF TP3](output/pdf/Helena_Gomes_PB_TP3.PDF).

**Pendência informada pela aluna:** colega adversário, URL/IP e confirmação de acesso
ainda não foram definidos. O planejamento registra isso explicitamente; não foi feito
pentest contra terceiro. Prontidão local da própria API foi verificada.

```powershell
python eda/regression_tp3.py
python -m scripts.build_regression_notebook
pytest tests/ -v
python -m scripts.run_zap --tp3
```

`/docs` está ativo com Swagger UI 5.34.0 self-hosted, assets verificados por SRI/hash,
sem CDN, scripts inline ou persistência de tokens. CSP específica permite assets e
requests somente da própria origem. O CI roda em push/PR, falha com pytest não-zero e
o check security-tests é exigido na main. Histórico TP2 segue abaixo.

## Evidências TP2

| Artefato | Local |
|---|---|
| Notebook executado / fonte | [eda_tp2.ipynb](eda/eda_tp2.ipynb), [eda_tp2.py](eda/eda_tp2.py) |
| EDA estruturada | [Relatório](reports/tp2/eda_report.md) |
| ZAP exportado | [HTML](reports/zap/zap-report.html), [JSON](reports/zap/zap-report.json) |
| Findings e método | [findings.md](reports/zap/findings.md) |
| OWASP, rate limit, DFD | [owasp_tp2.md](docs/owasp_tp2.md) |
| Testes executados | [tests_tp2.xml](reports/tests_tp2.xml) |
| PDF | [Helena_Gomes_PB_TP2.PDF](output/pdf/Helena_Gomes_PB_TP2.PDF) |

O GitHub pode mostrar o código do HTML: baixe o arquivo e abra no navegador. O JSON
também é evidência válida. O ZAP passivo não substitui pentest nem certifica ausência
de vulnerabilidades. Detalhes de escopo e aceites constam no documento de findings.

## Instalação (Python 3.12)

PowerShell, dentro da pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-lock.txt
python -c "import secrets; from pathlib import Path; Path('.env').write_text('JWT_SECRET=' + secrets.token_urlsafe(48) + '\nDATABASE_PATH=./tourshield.sqlite3\nCORS_ORIGINS=http://localhost:3000\n', encoding='utf-8')"
python -m scripts.create_user helena
uvicorn main:app --reload --no-proxy-headers --no-server-header
```

A geração de `.env` é para primeira instalação: sobrescrevê-lo troca a chave e invalida
tokens. A CLI pede senha de 12-1024 caracteres sem eco. Não há senha padrão nem registro
público. Se a política de execução bloquear a ativação, use os executáveis em
`.\.venv\Scripts\` diretamente. Em Linux/macOS: `source .venv/bin/activate`.
`requirements.txt` lista dependências diretas; `requirements-lock.txt` fixa também
as transitivas. O banco TP1 tem campos de usuários compatíveis; SQLModel cria a tabela
de reservas sem apagar usuários existentes.

Servidor local: http://127.0.0.1:8000. /health é público; contrato em /openapi.json.
Redoc permanece desativado; /docs agora usa assets locais com CSP própria. HSTS não protege
HTTP puro: HTTPS é obrigatório fora do desenvolvimento em loopback. O scan usa HTTPS.
`--reload` é de desenvolvimento; o limiter deste TP suporta apenas um processo/worker.

## Rotas e exemplos

| Rota | Acesso / resultado |
|---|---|
| GET /health | Público; 200 |
| POST /auth/token | Form username/password; JWT ou 401; campos extras 422; excesso 429 |
| POST /predict | Bearer + JSON message/GPS opcional; placeholder; sem token 401 |
| POST /reservations | Bearer + JSON destination; cria recurso local (201) com owner do token |
| GET /reservations/{id} | Somente proprietário; 404 tanto para inexistente quanto de outro usuário |

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
$credential = Get-Credential -UserName helena
$login = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/auth/token -Body @{username=$credential.UserName; password=$credential.GetNetworkCredential().Password}
$headers = @{Authorization="Bearer $($login.access_token)"}
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/predict -Headers $headers -ContentType application/json -Body '{"message":"Quero reservar hotel"}'
$reservation = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/reservations -Headers $headers -ContentType application/json -Body '{"destination":"Recife"}'
Invoke-RestMethod -Uri "http://127.0.0.1:8000/reservations/$($reservation.id)" -Headers $headers
```

JWT HS256 de 15 min, Argon2id, conta ativa checada em cada requisição. Inputs herdam
`extra='forbid'`, inclusive formulário de login. Não enviar owner/status no body: serão
rejeitados. SQLModel usa expressões parametrizadas, sem SQL raw. Texto/GPS não são
persistidos; destino da reserva é armazenado e protegido por ownership.

Login: **5 requisições/IP/60 s**, janela deslizante, sexta retorna 429 + Retry-After.
Conta sucessos/falhas, antes de parsing e Argon2. Não usa X-Forwarded-For; mantenha
`--no-proxy-headers`. Estado em memória, limitado a 10.000 IPs; reinício limpa os buckets.
Produção com vários workers precisa de limiter compartilhado e política para NAT/proxy.

Headers obrigatórios e CSP aplicados também aos erros. CORS padrão só aceita
http://localhost:3000; configure `CORS_ORIGINS` com origens exatas separadas por vírgula,
sem wildcard ou caminho, antes de iniciar. Host allowlist: localhost/127.0.0.1 (e testserver
para pytest). Body limitado a 16 KiB e leitura a 10 s. Logs JSON guardam metadados de
requisição/status, sem senha, Bearer, mensagem ou GPS. Consultar a matriz OWASP para limites.

## EDA, teste estatístico e pytest

```powershell
python eda/eda.py
python eda/eda_tp2.py
python -m scripts.build_notebook_tp2
pytest tests/
# Para regenerar a evidência XML:
pytest tests/ --junitxml=reports/tests_tp2.xml
```

Não requer rede para EDA: dataset presente em data/. O notebook TP2 foi executado e
inclui heatmaps Pearson/Spearman, dois scatters, violin plot e Mann-Whitney U bilateral
da H2 do TP1, com efeito e IC bootstrap. Resultado é exploratório e não valida fraude.
O TP1 permanece em eda/eda.ipynb e reports/analysis.md.

## Dataset, licença e justificativa

**CLINC150**, recorte curado de 20 intenções, 3.000 mensagens. Autores: Stefan Larson
et al. (2019), Clinc. [Fonte original](https://github.com/clinc/oos-eval),
[artigo EMNLP-IJCNLP](https://aclanthology.org/D19-1131/),
[licença CC BY 3.0 Unported](https://creativecommons.org/licenses/by/3.0/).
Cópia em data/LICENSE-CLINC150.txt. Código do projeto sob MIT.

Escolhido por conter texto e intenção supervisionada, reservas de voo/hotel, bagagem,
aluguel, localização e recompensas. É seleção própria de 20 rótulos, não domínio oficial
único. Textos em inglês e de crowdsourcing, não chamados reais. Recompensas são genéricas;
não há GPS, transações ou fraude confirmada. Não inferir elegibilidade de benefício.

data/provenance.json registra commit, URLs e SHA-256. Transformações: seleção de rótulos,
ID/split adicionados, sem tradução. `python -m scripts.prepare_data` reconstrói o recorte
pela revisão fixada (requer rede); `python eda/eda.py` reconstrói a versão limpa.

## Reproduzir o ZAP e gerar PDF

```powershell
# Windows; requer OpenSSL (ex.: Git for Windows):
python -m scripts.setup_zap
python -m scripts.run_zap
# Auditoria de dependências (requer rede):
python -m pip install -r requirements-security.txt
python -m pip_audit -r requirements-lock.txt -f json -o reports/dependency-audit.json
# PDF (após EDA, testes e ZAP):
python -m pip install -r requirements-report.txt
python -m scripts.build_report_tp2
```

O runner usa ferramentas portáteis em tmp/, somente loopback, contas/chaves/certificado
descartáveis e modo safe/passivo. Exporta HTML, JSON, regras habilitadas e ledger de
requisições. Apenas segredos efêmeros são redigidos na exportação. Não muda trust store
do sistema. Veja reports/zap/findings.md antes de reproduzir.

## Estrutura

```text
main.py                  # FastAPI + configuração de middleware
app/                     # SQLModel, schemas, JWT, limiter, auditoria
  routes/                # health, auth, predict, reservations
data/                    # bruto, CSVs, licença, proveniência
eda/                     # TP1 e TP2: scripts + notebooks executados
tests/                   # autenticação, BOLA, input, headers, CORS, limiter
scripts/                 # cadastro, dados, notebooks, ZAP, PDF
reports/tp2/             # EDA estruturada, estatística, heatmap e scatters
reports/zap/             # HTML/JSON ZAP, findings e escopo
docs/                    # OWASP, DFD, CIA e entrega
output/pdf/              # Helena_Gomes_PB_TP1.PDF e Helena_Gomes_PB_TP2.PDF
```

Para laboratório de pentest local, configure DATABASE_PATH=./pentest.sqlite3 no .env
e execute `python -m scripts.seed_pentest`. Cria duas contas fictícias e reservas;
senhas e IDs ficam somente em tmp/pentest-credentials.json, ignorado pelo Git. Não
publique esse arquivo. Loopback não é endereço acessível por colega remoto.

PDF TP3: instale requirements-report.txt e execute `python -m scripts.build_report_tp3`
após os notebooks, testes, scan e evidência do CI. A geração não resolve a pendência externa.

Orientações finais: [entrega TP3](docs/delivery_tp3.md). TP1 e TP2 permanecem como
histórico; auditoria e limites atuais estão em docs/audit_final_tp3.md.

## Entrega TP5 — memória persistente, nova ferramenta, tool_use_behavior/tool_choice e pentest adversarial

- **Correção da pendência crítica do TP4** (feedback do professor: validar o agente com um
  modelo de linguagem real, não um double determinístico): [`app/agent.py`](app/agent.py)
  `build_agent()` aceita um modelo remoto via `OPENAI_API_KEY`/`OPENAI_MODEL` e, quando não há
  chave da própria OpenAI, também `OPENAI_BASE_URL` para apontar para qualquer provedor
  compatível com a API da OpenAI (ex.: [Groq](https://console.groq.com/keys), que tem camada
  gratuita sem cartão de crédito, ou o endpoint OpenAI-compatível gratuito do Google AI
  Studio/Gemini) — continua sendo um modelo de linguagem real e hospedado, não uma simulação.
  O script [`scripts/demo_agent_real_llm_tp5.py`](scripts/demo_agent_real_llm_tp5.py) roda a
  mesma demonstração de três turnos do TP4, mas com o modelo de verdade interpretando,
  decidindo usar a ferramenta e redigindo a resposta — **pendente de uma chave (OpenAI ou de
  um provedor compatível) para ser executado**; sem chave, o script recusa rodar com uma
  mensagem clara em vez de simular.
- **Memória persistente (SQLiteSession):** [`scripts/demo_session_tp5.py`](scripts/demo_session_tp5.py)
  roda em duas (ou mais) execuções **separadas** do processo Python, com o mesmo
  `--conversation-id`, e prova que o histórico sobrevive ao reinício
  (`reports/tp5/session_persistence.json`, 0 → 4 → 8 itens entre a 1ª e a 2ª chamada).
- **Nova ferramenta tipada:** `check_reservation_status` (Pydantic `ReservationStatusQuery`
  em [`app/models.py`](app/models.py)) consulta `GET /reservations/{id}` da própria API.
- **`tool_use_behavior` e `tool_choice`:** [`scripts/demo_tool_behavior_tp5.py`](scripts/demo_tool_behavior_tp5.py)
  compara, com a mesma mensagem de entrada, o comportamento padrão (`run_llm_again`, 2
  chamadas ao modelo), `stop_on_first_tool` (1 chamada, resposta final = saída bruta da
  ferramenta) e `tool_choice` forçado (ferramenta efetivamente chamada ignora o conteúdo da
  mensagem) — ver `reports/tp5/tool_behavior_comparison.md`.
- **Pentest adversarial contra a API do colega** (EduBot Analytics,
  `https://edubot-analytics.onrender.com/`, autorização por escrito recebida da
  desenvolvedora): [`pentest/relatorio-final.md`](pentest/relatorio-final.md), com 3
  vulnerabilidades confirmadas (evasão de WAF, exceção não tratada/500 em ID fora da faixa,
  falta de *output encoding* em campo de texto livre) e evidência bruta em
  `pentest/evidencias/pentest_tp5/`.
- **Resposta ao colega sobre o TourShield:** [`pentest/resposta-colega.md`](pentest/resposta-colega.md)
  — **não entregue pelo colega**, apesar de contatado por esta dupla; documentado como
  pendência não imputável a esta entrega.
- **PDF:** [`output/pdf/Helena_Gomes_e_Maria_Paula_PB_TP5.PDF`](output/pdf/Helena_Gomes_e_Maria_Paula_PB_TP5.PDF),
  gerado por `python -m scripts.build_report_tp5`.

```powershell
python -m scripts.demo_session_tp5 --turn 1
python -m scripts.demo_session_tp5 --turn 2
python -m scripts.demo_session_tp5 --dump
python -m scripts.demo_tool_behavior_tp5
python -m scripts.demo_agent_real_llm_tp5   # requer OPENAI_API_KEY/OPENAI_MODEL no .env
pytest tests/ -v
```
