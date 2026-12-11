"""Review the twelve supplied criteria and consolidate the academic report from evidence."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    rows=[
        (1,'TF-IDF + estimador e GridSearchCV','Demonstrou','eda/classification_tp4.ipynb; reports/tp4/grid_search.csv',
         'Notebook executado; C={0.1,1,10} e min_df={1,2,3}: nove combinações.','Sem pendência específica.'),
        (2,'Matriz de confusão, F1 por classe e ROC-AUC interpretados','Demonstrou','reports/tp4/metrics_by_class.csv; auc_by_class.csv; figures/',
         'Vinte classes; matriz e ROC-AUC one-vs-rest macro, com interpretação no notebook/PDF.','AUC não foi confundida com acurácia ou calibração.'),
        (3,'Baseline e justificativa de aprendizado útil','Demonstrou','reports/tp4/metrics.csv; docs/implementation_tp4.md',
         'Dummy: acurácia 5%; modelo final: 93,67%, macro-F1 0,9356; ganho e limites discutidos.','Validação externa em português não foi alegada.'),
        (4,'POST /classify com texto, JWT, intenção e probabilidade','Demonstrou','app/routes/classify.py; tests/test_tp4.py; reports/tp4/functional_api.json',
         'HTTP 200 com sessão válida; 401 sem token/inválido; retorno do modelo real.','Sem pendência específica.'),
        (5,'Serialização e carregamento na inicialização','Demonstrou','models/intent_classifier.joblib; models/manifest.json; main.py',
         'Artefato no repositório; hash/versão e preload no lifespan cobertos por teste.','Joblib exige origem confiável, mesmo com hash.'),
        (6,'Agente autônomo com Agent, Runner e function_tool para /classify','Parcial','app/agent.py; scripts/demo_agent_tp4.py; tests/test_tp4.py',
         'SDK e ferramenta executados, consumindo a API real; modo remoto implementado.',
         'Geração/seleção demonstrada usa modelo determinístico. Autonomia com LLM hospedado não foi validada; não marcar integralmente numa leitura estrita.'),
        (7,'Três turnos reconhecendo intenções e respondendo adequadamente','Parcial','reports/tp4/agent_conversation.json e .md',
         'Três turnos executados: book_hotel, rewards_balance e cancel_reservation; classificações reais.',
         'Resposta textual determinística. Exige validação com LLM ou aceite explícito do professor para demonstração integral.'),
        (8,'Ao menos dois ataques JWT com jwt_tool, método/resultado/evidência','Demonstrou','pentest/edubot_resultados.md B.3; evidencias/edubot/jwt_*',
         'jwt_tool -X a: variante enviada ao recurso próprio, 401; -C -d: seis candidatos, sem correspondência; stdout/tempo registrados.',
         'Sucesso do ataque não é requisito. RS256/HS256 não foi executado porque o fluxo observado é HS256.'),
        (9,'Reconhecimento ativo com Kiterunner e Nmap','Pendente de execução','pentest/edubot_resultados.md B.2; documentation_probe.json',
         'Quatro operações conhecidas pela OpenAPI e leitura de health.',
         'Nenhuma execução Kiterunner/Nmap. Inventário documental não cumpre exigência nominal; IPs compartilhados Render não estão no escopo.'),
        (10,'BOLA/BFLA/IDOR e fuzzing com Burp Intruder ou Wfuzz','Parcial','pentest/edubot_resultados.md B.4-B.5; authorized_http.json',
         'A/B nos IDs 6/7: próprio 200 e cruzado 404; sete entradas inválidas retornaram 422.',
         'Executado por HTTPX, não Burp/Wfuzz. BFLA carece de rota administrativa e controle positivo no alvo. Não marcar integralmente.'),
        (11,'Log por ataque com método, payload, resposta e evidência','Demonstrou','pentest/log_parcial.md; pentest/RELATORIO_TP4.md; evidencias/edubot/',
         'Categorias separadas; 21 respostas HTTPS reais e stdout sanitizado, com pendências explícitas.','Saídas de ferramentas ausentes não foram inventadas.'),
        (12,'Avaliação preliminar e hipóteses fundamentadas','Demonstrou','pentest/edubot_resultados.md B.7; pentest/RELATORIO_TP4.md',
         'Nenhuma falha confirmada nos casos; hipóteses condicionais sobre iss/aud, expiração, rotas não publicadas e limites por IP.',
         'Hipóteses não são apresentadas como vulnerabilidades comprovadas.')]
    criteria=[dict(number=n,criterion=c,status=s,file=f,evidence=e,limitation=l,
                   strict_binary='Demonstrou o item' if s=='Demonstrou' else 'Não demonstrou integralmente o item') for n,c,s,f,e,l in rows]
    remote=json.loads((ROOT/'pentest/evidencias/edubot/authorized_http.json').read_text(encoding='utf-8'))
    tools=json.loads((ROOT/'pentest/evidencias/edubot/jwt_tool_results.json').read_text(encoding='utf-8'))
    assert len(remote)==21 and tools['observed_token']['alg']=='HS256'
    for path in ['eda/classification_tp4.ipynb','models/intent_classifier.joblib','reports/tests_defensive_tp4.xml']:
        assert (ROOT/path).exists()
    counts={s:sum(x['status']==s for x in criteria) for s in ['Demonstrou','Parcial','Pendente de execução']}
    review={'date':'2026-11-23','authors':['Helena Gomes','Maria Paula'],'criteria':criteria,'counts':counts,
            'strict_demonstrated_fraction':counts['Demonstrou']/12,
            'interpretation':'Conferência conservadora; não é nota ou garantia da avaliação do professor.'}
    (ROOT/'reports/tp4/rubric_review.json').write_text(json.dumps(review,indent=2,ensure_ascii=False),encoding='utf-8',newline='\n')
    text=['# TP4 - Conferência dos 12 critérios oficiais fornecidos','**Helena Gomes e Maria Paula | 23/11/2026**',
          '**Resultado conservador: 8 demonstrados, 3 parciais e 1 pendente.** Somente itens integrais: **8/12 = 66,7%**. A aceitação de demonstrações parciais cabe ao professor; isto não estima nota.',
          'A matriz anterior de 11/12 (91,7%) era uma decomposição própria do recorte funcional, não esta rubrica oficial. Foi substituída para não confundir cobertura do desenvolvimento com atendimento integral do TP4.',
          '| Item | Critério | Status | Arquivo |','|---:|---|---|---|']
    text += [f'| {r["number"]} | {r["criterion"]} | {r["status"]} | {r["file"]} |' for r in criteria]
    for r in criteria:
        text += ['',f'## Item {r["number"]} - {r["status"]}',r['evidence'],r['limitation'],
                 '**Marcação binária conservadora:** '+r['strict_binary']+'.']
    text += ['', '## O que falta para atendimento integral',
             '- Itens 6–7: validar o agente com LLM configurado ou obter aceite explícito da geração determinística. Não há chave OpenAI nesta entrega.',
             '- Item 9: execução real de Kiterunner/Nmap em ambiente/escopo aprovado. Não extrapolar a autorização do hostname aos IPs compartilhados do Render.',
             '- Item 10: evidência real de Burp Intruder/Wfuzz e função administrativa testável com controle positivo, se existente. Não inventar BFLA onde não há rota.',
             'Os 85 testes locais do TourShield não foram contabilizados como testes da API EduBot. Os registros remotos permanecem separados e sanitizados.']
    (ROOT/'docs/verification_tp4.md').write_text('\n\n'.join(text).replace('|\n\n|','|\n|')+'\n',encoding='utf-8',newline='\n')
    lines=['# TP4 - Relatório de avaliação de segurança autorizada',
           '## 1. Identificação','**Projeto:** TourShield. **Integrantes:** Helena Gomes e Maria Paula. Atualização: 23/11/2026.',
           'Aplicação própria: https://github.com/lenagomesz/tourshield-api-pb-tp1. Alvo acadêmico autorizado: EduBot Analytics, contatos declarados Patricia Dias Rodrigues e Maitê Silva.',
           '## 2. Escopo e autorização',
           'A mensagem escrita disponibiliza https://edubot-analytics.onrender.com/ e duas contas de teste para avaliação acadêmica. O registro não confidencial está em [edubot_escopo.md](edubot_escopo.md). Foram usados somente HTTPS no hostname exato e as fixtures A/B. Outros hosts, infraestrutura compartilhada Render, carga e dados de terceiros ficaram excluídos.',
           '## 3. Ambiente e ferramentas',
           'TourShield: pipeline/API/agente e 85 testes locais preservados. EduBot: 21 requisições HTTPS, HTTPX/PyJWT e jwt_tool 2.3.0 para geração none/cracking offline. SDK/API do agente executados com geração textual simulada. Kiterunner, Nmap, Gobuster, Burp Intruder e Wfuzz não foram executados nesta avaliação e não recebem evidência fictícia.',
           '## 4. Metodologia',
           '| Categoria | Objetivo/pré-requisito | Procedimento e interpretação |','|---|---|---|',
           '| JWT | Sessão própria válida e rota protegida | Comparar controle 200 com variantes inválidas; none gerado por jwt_tool; lista curta offline. 401 não comprova toda a implementação |',
           '| Reconhecimento | Contrato disponível e escopo de host | Ler Swagger/OpenAPI; distinguir publicado de descoberto. Scanners continuam pendentes |',
           '| Autorização | Duas contas e recursos de ambas | Criar duas fixtures, trocar somente token/ID, comparar 200/404. BFLA exige função existente e controle privilegiado, ausentes |',
           '| Validação/fuzzing | Schema conhecido e volume limitado | Casos explícitos de branco/tipo/extra/limite e IDs inválidos, em série. HTTPX não é evidência de Burp/Wfuzz |',
           '',
           'Foram adotados intervalo mínimo de 1,05 s, uma requisição por vez, TLS verificado e nenhum redirect. Apenas duas solicitações fictícias foram persistidas (IDs 6 e 7); não há DELETE documentado para limpeza pelo testador. Senhas, JWTs e dados alheios às fixtures não integram a publicação.',
           '## 5. Avaliação JWT',
           'O token observado declara HS256 e exp-iat=1.800 s. Dois logins e controles válidos funcionaram. Sem token, token malformado, assinatura alterada e none retornaram 401. jwt_tool -X a gerou a variante; jwt_tool -C -d terminou seis candidatos sem encontrar segredo. O segredo não foi demonstrado robusto por isso. Métodos, tempos e stdout sanitizado estão no adendo B.3.',
           'RS256 para HS256 não foi executado porque não há fluxo RSA/chave pública recebida. A alteração isolada de header para HS384 também invalidou a assinatura, portanto não isola o motivo da rejeição. Verificação com token legítimo expirado está pendente.',
           '## 6. Reconhecimento da API',
           'Contrato obtido com HTTP 200 após timeout inicial: GET /health, POST /auth/token, POST /predict e GET /solicitacoes/{solicitacao_id}. São operações publicadas, não descobertas pelo Kiterunner. Nmap/Kiterunner/Gobuster permanecem pendentes; não houve varredura dos IPs compartilhados Render.',
           '## 7. BOLA/BFLA/IDOR',
           'Conta A criou ID 6 e B criou ID 7 (200). Leituras próprias: 200; A→7 e B→6: 404. Não houve acesso cruzado nos dois casos. O contrato não expõe função administrativa nem conta privilegiada para controle positivo: BFLA permanece inconclusivo. O teste de IDOR foi feito por HTTPX, não por Burp Intruder.',
           '## 8. Fuzzing e validação',
           'Mensagem branca, numérica, com owner extra e 2.001 caracteres retornaram 422. ID zero, ID textual e JSON truncado também retornaram 422. Foram sete casos explícitos, não uma campanha ampla. Burp/Wfuzz e SQL injection não foram executados; nenhum resultado dessas etapas foi fabricado.',
           '## 9. Evidências',
           '- [Log consolidado](log_parcial.md) e [adendo remoto detalhado](edubot_resultados.md).',
           '- [Requisições, payloads e respostas sanitizados](evidencias/edubot/authorized_http.json).',
           '- [Resumo da janela e fixtures](evidencias/edubot/authorized_summary.json).',
           '- [Proveniência, flags e resultados jwt_tool](evidencias/edubot/jwt_tool_results.json), [none stdout](evidencias/edubot/jwt_none_tool.txt), [cracking stdout](evidencias/edubot/jwt_dictionary_tool.txt).',
           '- [Leitura documental](evidencias/edubot/documentation_probe.json) e [contrato público com exemplo JWT omitido](evidencias/edubot/openapi_documental.json).',
           '- [JUnit de 85 testes próprios](../reports/tests_defensive_tp4.xml), sem atribuição desses resultados ao EduBot.',
           'Os 21 registros individuais do adendo incluem método, entrada e resposta. Os hashes estão em evidencias/edubot/SHA256SUMS.txt. Não há screenshots reconstruídos.',
           '## 10. Vulnerabilidades confirmadas e suspeitas',
           '**Confirmadas:** nenhuma nos casos exercitados. Ausência de achado não significa ausência de vulnerabilidade.',
           '**Hipóteses condicionais:** ausência de iss/aud no token observado pode merecer revisão de vinculação de contexto, se houver chaves compartilhadas; expiração real ainda não foi isolada; rotas não publicadas poderiam aplicar ownership distinto; tratamento de IP/contadores em proxy/múltiplos processos depende de revisão. Nenhuma dessas condições foi comprovada. As hipóteses e próximos testes de baixo impacto estão detalhados em B.7.',
           '## 11. Recomendações e próximos passos',
           'Preservar validação de assinatura e propriedade, rejeição de extras e erros genéricos observados. Rever contexto/expiração de tokens e configuração de limites com as responsáveis, em vez de concluir segurança só por status. Combinar ambiente isolado/escopo para ferramentas pendentes e função administrativa, se houver. Informar às responsáveis os IDs 6 e 7 para eventual limpeza. Não ampliar o escopo para alcançar uma rubrica.',
           '## 12. Conclusão',
           'O classificador e a API têm evidências funcionais; a integração SDK/ferramenta está executada, mas a geração é simulada. A avaliação do EduBot registrou 21 respostas reais e dois procedimentos jwt_tool, sem bypass nos casos testados. A rubrica completa ainda não está integralmente demonstrada: 8 itens completos, 3 parciais e 1 pendente em leitura conservadora. A decisão final é do professor.',
           'Conferência individual: [matriz oficial](../docs/verification_tp4.md). Os relatórios preservam limites e não substituem ferramentas/execuções ausentes por evidência local ou simulada.']
    (ROOT/'pentest/RELATORIO_TP4.md').write_text('\n\n'.join(lines).replace('|\n\n|','|\n|')+'\n',encoding='utf-8',newline='\n')
    print('Rubrica oficial: 8 demonstrados, 3 parciais e 1 pendente. RELATORIO_TP4.md gerado.')


if __name__=='__main__':main()
