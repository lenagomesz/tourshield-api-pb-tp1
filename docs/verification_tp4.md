# TP4 - Conferência dos 12 critérios oficiais fornecidos

**Helena Gomes e Maria Paula | 23/11/2026**

**Resultado conservador: 8 demonstrados, 3 parciais e 1 pendente.** Somente itens integrais: **8/12 = 66,7%**. A aceitação de demonstrações parciais cabe ao professor; isto não estima nota.

A matriz anterior de 11/12 (91,7%) era uma decomposição própria do recorte funcional, não esta rubrica oficial. Foi substituída para não confundir cobertura do desenvolvimento com atendimento integral do TP4.

| Item | Critério | Status | Arquivo |
|---:|---|---|---|
| 1 | TF-IDF + estimador e GridSearchCV | Demonstrou | eda/classification_tp4.ipynb; reports/tp4/grid_search.csv |
| 2 | Matriz de confusão, F1 por classe e ROC-AUC interpretados | Demonstrou | reports/tp4/metrics_by_class.csv; auc_by_class.csv; figures/ |
| 3 | Baseline e justificativa de aprendizado útil | Demonstrou | reports/tp4/metrics.csv; docs/implementation_tp4.md |
| 4 | POST /classify com texto, JWT, intenção e probabilidade | Demonstrou | app/routes/classify.py; tests/test_tp4.py; reports/tp4/functional_api.json |
| 5 | Serialização e carregamento na inicialização | Demonstrou | models/intent_classifier.joblib; models/manifest.json; main.py |
| 6 | Agente autônomo com Agent, Runner e function_tool para /classify | Parcial | app/agent.py; scripts/demo_agent_tp4.py; tests/test_tp4.py |
| 7 | Três turnos reconhecendo intenções e respondendo adequadamente | Parcial | reports/tp4/agent_conversation.json e .md |
| 8 | Ao menos dois ataques JWT com jwt_tool, método/resultado/evidência | Demonstrou | pentest/edubot_resultados.md B.3; evidencias/edubot/jwt_* |
| 9 | Reconhecimento ativo com Kiterunner e Nmap | Pendente de execução | pentest/edubot_resultados.md B.2; documentation_probe.json |
| 10 | BOLA/BFLA/IDOR e fuzzing com Burp Intruder ou Wfuzz | Parcial | pentest/edubot_resultados.md B.4-B.5; authorized_http.json |
| 11 | Log por ataque com método, payload, resposta e evidência | Demonstrou | pentest/log_parcial.md; pentest/RELATORIO_TP4.md; evidencias/edubot/ |
| 12 | Avaliação preliminar e hipóteses fundamentadas | Demonstrou | pentest/edubot_resultados.md B.7; pentest/RELATORIO_TP4.md |



## Item 1 - Demonstrou

Notebook executado; C={0.1,1,10} e min_df={1,2,3}: nove combinações.

Sem pendência específica.

**Marcação binária conservadora:** Demonstrou o item.



## Item 2 - Demonstrou

Vinte classes; matriz e ROC-AUC one-vs-rest macro, com interpretação no notebook/PDF.

AUC não foi confundida com acurácia ou calibração.

**Marcação binária conservadora:** Demonstrou o item.



## Item 3 - Demonstrou

Dummy: acurácia 5%; modelo final: 93,67%, macro-F1 0,9356; ganho e limites discutidos.

Validação externa em português não foi alegada.

**Marcação binária conservadora:** Demonstrou o item.



## Item 4 - Demonstrou

HTTP 200 com sessão válida; 401 sem token/inválido; retorno do modelo real.

Sem pendência específica.

**Marcação binária conservadora:** Demonstrou o item.



## Item 5 - Demonstrou

Artefato no repositório; hash/versão e preload no lifespan cobertos por teste.

Joblib exige origem confiável, mesmo com hash.

**Marcação binária conservadora:** Demonstrou o item.



## Item 6 - Parcial

SDK e ferramenta executados, consumindo a API real; modo remoto implementado.

Geração/seleção demonstrada usa modelo determinístico. Autonomia com LLM hospedado não foi validada; não marcar integralmente numa leitura estrita.

**Marcação binária conservadora:** Não demonstrou integralmente o item.



## Item 7 - Parcial

Três turnos executados: book_hotel, rewards_balance e cancel_reservation; classificações reais.

Resposta textual determinística. Exige validação com LLM ou aceite explícito do professor para demonstração integral.

**Marcação binária conservadora:** Não demonstrou integralmente o item.



## Item 8 - Demonstrou

jwt_tool -X a: variante enviada ao recurso próprio, 401; -C -d: seis candidatos, sem correspondência; stdout/tempo registrados.

Sucesso do ataque não é requisito. RS256/HS256 não foi executado porque o fluxo observado é HS256.

**Marcação binária conservadora:** Demonstrou o item.



## Item 9 - Pendente de execução

Quatro operações conhecidas pela OpenAPI e leitura de health.

Nenhuma execução Kiterunner/Nmap. Inventário documental não cumpre exigência nominal; IPs compartilhados Render não estão no escopo.

**Marcação binária conservadora:** Não demonstrou integralmente o item.



## Item 10 - Parcial

A/B nos IDs 6/7: próprio 200 e cruzado 404; sete entradas inválidas retornaram 422.

Executado por HTTPX, não Burp/Wfuzz. BFLA carece de rota administrativa e controle positivo no alvo. Não marcar integralmente.

**Marcação binária conservadora:** Não demonstrou integralmente o item.



## Item 11 - Demonstrou

Categorias separadas; 21 respostas HTTPS reais e stdout sanitizado, com pendências explícitas.

Saídas de ferramentas ausentes não foram inventadas.

**Marcação binária conservadora:** Demonstrou o item.



## Item 12 - Demonstrou

Nenhuma falha confirmada nos casos; hipóteses condicionais sobre iss/aud, expiração, rotas não publicadas e limites por IP.

Hipóteses não são apresentadas como vulnerabilidades comprovadas.

**Marcação binária conservadora:** Demonstrou o item.



## O que falta para atendimento integral

- Itens 6–7: validar o agente com LLM configurado ou obter aceite explícito da geração determinística. Não há chave OpenAI nesta entrega.

- Item 9: execução real de Kiterunner/Nmap em ambiente/escopo aprovado. Não extrapolar a autorização do hostname aos IPs compartilhados do Render.

- Item 10: evidência real de Burp Intruder/Wfuzz e função administrativa testável com controle positivo, se existente. Não inventar BFLA onde não há rota.

Os 85 testes locais do TourShield não foram contabilizados como testes da API EduBot. Os registros remotos permanecem separados e sanitizados.
