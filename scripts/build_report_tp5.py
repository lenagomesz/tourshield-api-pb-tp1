"""Academic TP5 report from executed agent/session and pentest evidence only."""
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Preformatted

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/tp5'
session=json.loads((OUT/'session_persistence.json').read_text(encoding='utf-8'))
behavior=json.loads((OUT/'tool_behavior_comparison.json').read_text(encoding='utf-8'))
suite=ET.parse(ROOT/'reports/tests_defensive_tp4.xml').getroot().find('testsuite')
assert suite is not None and int(suite.attrib['failures'])==0 and int(suite.attrib['errors'])==0
tests=int(suite.attrib['tests'])
repository='https://github.com/lenagomesz/tourshield-api-pb-tp1'
branch=repository+'/tree/tp4-classifier-agent'
NAVY,TEAL,LIGHT=[colors.HexColor(x) for x in ['#12334A','#16898C','#EAF3F5']]
styles=getSampleStyleSheet()
for name,font,size,lead,color in [
    ('TitleTS','Helvetica-Bold',30,35,NAVY),('SubTS','Helvetica',15,21,TEAL),
    ('AuthorsTS','Helvetica-Bold',17,25,NAVY),('BodyTS','Helvetica',10,15,NAVY),
    ('SmallTS','Helvetica',8,11,NAVY),('H1TS','Helvetica-Bold',20,25,NAVY),
    ('H2TS','Helvetica-Bold',12,17,TEAL),('CodeTS','Courier',8,11,NAVY)]:
    styles.add(ParagraphStyle(name=name,fontName=font,fontSize=size,leading=lead,
                            textColor=color,spaceAfter=9))
styles['CodeTS'].backColor=LIGHT
styles['CodeTS'].borderPadding=7
story=[]
def p(t,s='BodyTS'):story.append(Paragraph(t,styles[s]))
def title(n,t):p(f'{n:02d} / {t}','H1TS')
def page():story.append(PageBreak())
def table(rows,widths,small=False):
    t=Table([[Paragraph(escape(str(x)).replace('\n','<br/>'),styles['SmallTS' if small else 'BodyTS']) for x in r] for r in rows],colWidths=widths,repeatRows=1)
    t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),LIGHT),
        ('LINEBELOW',(0,0),(-1,0),1,TEAL),('LEFTPADDING',(0,0),(-1,-1),7),
        ('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    story.extend([t,Spacer(1,12)])
def code(lines):story.append(Preformatted('\n'.join(lines),styles['CodeTS']))

story.append(Spacer(1,35))
p('TOURSHIELD','TitleTS')
p('API de Turismo e Reservas','SubTS')
p('TP5 - Memória Persistente, Nova Ferramenta, tool_use_behavior/tool_choice e Pentest Adversarial','H1TS')
story.append(Spacer(1,20))
p('Helena Gomes','AuthorsTS')
p('Maria Paula','AuthorsTS')
p('Projeto de Bloco: Análise e Segurança de Agentes de IA [26E3_5]')
p('16 de dezembro de 2026')
story.append(Spacer(1,15))
table([['Memória','Ferramenta nova','Pentest adversarial'],
       [f'SQLiteSession\n{session["turns"][0]["items_in_session_before_this_turn"]}→'
        f'{session["turns"][-1]["items_in_session_after_this_turn"]} itens entre execuções',
        'check_reservation_status\n(Pydantic + GET /reservations/{id})',
        '3 vulnerabilidades confirmadas\n(EduBot Analytics, autorizado)']],[165,165,165])
p('<b>Escopo consolidado:</b> correção da pendência crítica do TP4 (preparação para modelo real), memória persistente entre execuções separadas do processo, nova ferramenta tipada chamada pelo agente, comparação de tool_use_behavior/tool_choice, e pentest adversarial autorizado contra a API de um colega (EduBot Analytics), com resposta sobre o TourShield pendente por falta de entrega do colega responsável.')
p(f'<link href="{branch}" color="#16898C">Repositório de continuidade - branch TP4/TP5</link>')
page()

title(1,'Introdução e escopo do TP5')
p('O TP5 estende o agente do TourShield (TP4) com memória de conversa persistente em disco, uma segunda ferramenta tipada chamada pelo próprio ciclo de raciocínio do agente, e uma comparação controlada de duas configurações do Agents SDK (tool_use_behavior e tool_choice). A segunda metade da entrega é um pentest adversarial, com autorização por escrito, contra a API de colegas de turma (EduBot Analytics), seguido da resposta a um pentest equivalente que um colega faria contra o próprio TourShield.')
table([['Item do enunciado','Onde está implementado'],
       ['Memória persistente (SQLiteSession)','app/agent.py (build_session); scripts/demo_session_tp5.py'],
       ['Ferramenta nova com Pydantic','app/models.py (ReservationStatusQuery); app/agent.py (check_reservation_status)'],
       ['tool_use_behavior / tool_choice','scripts/demo_tool_behavior_tp5.py; reports/tp5/tool_behavior_comparison.md'],
       ['Pendência crítica do TP4 (modelo real)','app/agent.py (OPENAI_BASE_URL); scripts/demo_agent_real_llm_tp5.py'],
       ['Pentest adversarial (EduBot Analytics)','pentest/relatorio-final.md; pentest/evidencias/pentest_tp5/'],
       ['Resposta ao colega sobre o TourShield','pentest/resposta-colega.md']],[230,265],small=True)
page()

title(2,'Memória persistente com SQLiteSession')
p('O agente passou a aceitar uma SQLiteSession identificada por um conversation_id, gravada em reports/tp5/agent_sessions.sqlite3. O teste decisivo não foi reiniciar um laço dentro do mesmo processo: foram duas chamadas de `python -m scripts.demo_session_tp5`, cada uma um processo Python novo, separadas no tempo, usando o mesmo conversation_id.')
turns=session['turns']
rows=[['Turno','Processo','Itens antes','Itens depois','Mensagem do usuário','Resposta do TourShield']]
for t in turns:
    rows.append([t['turn'],'Novo processo Python',t['items_in_session_before_this_turn'],
                 t['items_in_session_after_this_turn'],t['user_text'],t['assistant_reply']])
table(rows,[35,75,55,55,140,150],small=True)
p('O segundo turno começou já com os itens do primeiro turno (gravados por um processo que já havia terminado), confirmando a persistência real entre execuções, não apenas dentro de um mesmo laço de eventos. O segundo turno também exercitou a nova ferramenta `check_reservation_status`, criando e depois consultando uma reserva real na API local.')

title(3,'Nova ferramenta tipada: check_reservation_status')
p('A ferramenta recebe um `reservation_id` validado por um modelo Pydantic (`ReservationStatusQuery`, em app/models.py, com `extra="forbid"` como o restante do contrato), chama `GET /reservations/{id}` da própria API TourShield autenticada com o token da sessão, e devolve o status da reserva ou um erro genérico (404 tratado, falhas de rede tratadas). Ela foi efetivamente chamada pelo agente no segundo turno da demonstração de memória acima, não apenas declarada.')
page()

title(4,'tool_use_behavior e tool_choice')
p('Três cenários, com a mesma mensagem de entrada e o mesmo agente, variando apenas a configuração:')
rows=[['Cenário','tool_use_behavior','tool_choice','Chamadas ao modelo','Ferramenta chamada']]
for s in behavior:
    rows.append([s['label'],s['tool_use_behavior'],str(s['tool_choice']),s['model_invocations'],', '.join(s['tools_actually_called'])])
table(rows,[150,110,110,70,55],small=True)
p('<b>Padrão (run_llm_again):</b> o modelo é chamado duas vezes — decide a ferramenta e depois redige a resposta final em linguagem natural a partir do resultado.')
p('<b>stop_on_first_tool:</b> o modelo é chamado apenas uma vez; o Runner para assim que a ferramenta executa e devolve a saída bruta da ferramenta como resposta final, sem uma segunda chamada ao modelo.')
p('<b>tool_choice forçado:</b> mesmo com uma mensagem que naturalmente seria roteada para `classify_intent` (pergunta sobre saldo de recompensas), a ferramenta efetivamente chamada foi `check_reservation_status`, porque tool_choice obrigou essa escolha independentemente do conteúdo da mensagem.')

title(5,'Pendência crítica do TP4: preparação para modelo real')
p('O feedback do TP4 apontou que um mecanismo determinístico simulando o modelo de linguagem impede validar a capacidade autônoma do agente. `build_agent()` já aceita um modelo remoto via OPENAI_API_KEY/OPENAI_MODEL, e passou a aceitar também OPENAI_BASE_URL, permitindo usar qualquer provedor compatível com a API da OpenAI (por exemplo Groq ou o endpoint compatível do Google AI Studio/Gemini) quando não há uma chave da própria OpenAI disponível. O script scripts/demo_agent_real_llm_tp5.py está pronto e testado para recusar rodar com uma mensagem clara na ausência de qualquer chave, em vez de simular — mas não pôde ser executado de fato nesta entrega por não haver, até o momento, uma chave real disponível para a dupla.')
page()

title(6,'Metodologia do pentest adversarial')
p('Alvo: EduBot Analytics API (colegas Patricia Dias Rodrigues e Maitê Silva), https://edubot-analytics.onrender.com/, com autorização por escrito recebida da própria desenvolvedora da API, incluindo duas credenciais de teste (aluno.teste, aluno.teste2). O ambiente de nuvem usado nesta entrega não tem acesso direto a hosts externos; os testes foram executados a partir de requisições HTTP reais feitas no navegador do computador da aluna.')
p('Fases: reconhecimento via openapi.json; autenticação com as duas contas de teste; exploração de injeção (SQL/NoSQL/XSS) e evasão de WAF; exploração avançada (mass assignment, BOLA, condição de corrida, rate-limit bypass, forjamento de JWT); confirmação pós-exploração relendo os recursos criados; documentação em pentest/evidencias/pentest_tp5/.')
p('<b>Limitação de ferramentas:</b> SQLmap, jwt_tool, Nmap, Kiterunner e Burp Suite/Intruder/Collaborator não puderam ser executados no formato binário/literal nesta atividade, por falta de terminal com acesso à internet externa tanto no ambiente de nuvem quanto no computador da aluna (apenas um navegador automatizado estava disponível). Os mesmos payloads e a mesma lógica de ataque foram reproduzidos manualmente via requisições HTTP reais, o que preserva a validade do teste, mas não produz o comando/output literal dessas ferramentas. Essa limitação é registrada aqui com a mesma transparência usada no restante do projeto.')

title(7,'Vulnerabilidades confirmadas (EduBot Analytics)')
vulns=[
 ('Evasão de WAF por ofuscação de palavra-chave SQL','POST /predict, POST /classify',
  'CVSS 3.1 4.3 (AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:N/A:N)',
  'O WAF Cloudflare bloqueia "DROP TABLE" em texto puro, mas comentário SQL inline (DR/**/OP TA/**/BLE) ou tabs no lugar de espaços passam direto (200 OK). A aplicação não foi comprometida (consulta parametrizada), mas o WAF não é confiável como única defesa.'),
 ('Exceção não tratada (HTTP 500) em identificador fora da faixa','GET /solicitacoes/{id}',
  'CVSS 3.1 5.3 (AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:N/A:L)',
  'Um ID de 36 dígitos não é rejeitado pela validação (só minimum=1, sem maximum) e derruba a requisição com 500 genérico, sem stack trace exposto.'),
 ('Ausência de output encoding no campo mensagem','POST /predict / GET /solicitacoes/{id}',
  'CVSS 3.1 3.1 (AV:N/AC:L/PR:L/UI:R/S:U/C:N/I:L/A:N, condicional)',
  '<script>alert(1)</script> é aceito e devolvido sem escaping. Não há XSS demonstrável hoje (API só-JSON, sem sink HTML), mas seria XSS armazenado real se um consumidor futuro renderizasse o campo em HTML.'),
]
rows=[['Vulnerabilidade','Endpoint','CVSS','Descrição e impacto']]
for v in vulns:rows.append(list(v))
table(rows,[115,80,110,190],small=True)
p('Vulnerabilidades testadas e NÃO encontradas (com evidência em pentest/evidencias/pentest_tp5/outros_testes.json): BOLA/ownership, mass assignment, forjamento de JWT (alg=none e assinatura trocada), operadores NoSQL-style, GraphQL (não aplicável, sem endpoint), SSRF/XXE (não aplicável, sem superfície), rate-limit bypass via spoofing de IP, CORS, enumeração de usuário no login, erros verbosos.')
page()

title(8,'Resposta ao colega sobre o TourShield')
p('O colega responsável por avaliar o próprio TourShield desta dupla foi contatado e, até o fechamento desta entrega, não enviou nenhum relatório ou achado. Sem esse relatório não há vulnerabilidade de terceiro para analisar causa raiz e propor correção — pentest/resposta-colega.md documenta essa pendência explicitamente, como uma falha de entrega do colega, não desta dupla, e referencia a avaliação defensiva própria já existente (pentest/log_parcial.md, TP4) como linha de base disponível.')

title(9,'Lições aprendidas e reflexão')
p('Um WAF não substitui validação de entrada/consulta parametrizada: o achado mais instrutivo foi o bypass do WAF não se traduzir em impacto real, porque a aplicação já usa consulta parametrizada por baixo. Validação de schema estrita (extra="forbid") e ownership por query filtrada pelo usuário do token continuam sendo os controles que mais evitam vulnerabilidade de verdade — mesmo padrão já usado no próprio TourShield. Nem toda categoria do OWASP API Top 10 está presente em todo sistema real (GraphQL e SSRF/XXE não existem no EduBot); documentar "não aplicável, com evidência" é tão válido quanto reportar uma falha. Retrospectivamente, a dupla rodaria jwt_tool/Nmap/Kiterunner/Burp Suite desde o TP4, num ambiente com terminal e rede completos, em vez de descobrir a limitação de ambiente só no TP5.')

title(10,'Conclusão')
p(f'O TourShield mantém {tests} testes de segurança aprovados e nenhuma regressão introduzida pelas mudanças do TP5. O agente ganhou memória persistente real (comprovada entre processos separados), uma segunda ferramenta tipada efetivamente exercitada pelo ciclo de raciocínio, e uma comparação documentada de tool_use_behavior/tool_choice. O pentest contra a API do colega confirmou três vulnerabilidades pontuais de severidade baixa/média, sem comprometer dados de outros usuários nem burlar autenticação — e documentou com igual rigor o que foi testado e não encontrado. As duas pendências remanescentes (modelo de linguagem real e resposta ao colega) dependem de insumos externos a esta dupla: uma chave de API ainda não disponível, e um relatório que o colega responsável não entregou.')
p(f'<b>Repositório:</b> <link href="{repository}" color="#16898C">{repository}</link>','SmallTS')
p(f'<b>Entrega TP5:</b> <link href="{branch}" color="#16898C">branch tp4-classifier-agent</link>','SmallTS')
p('<link href="https://openai.github.io/openai-agents-python/sessions/" color="#16898C">OpenAI Agents SDK: Sessions (SQLiteSession)</link>','SmallTS')
p('<link href="https://openai.github.io/openai-agents-python/agents/#forcing-tool-use" color="#16898C">OpenAI Agents SDK: tool_use_behavior e tool_choice</link>','SmallTS')
p('<link href="https://owasp.org/API-Security/editions/2023/en/0x11-t10/" color="#16898C">OWASP API Security Top 10 (2023)</link>','SmallTS')

def footer(canvas,doc):
    canvas.setStrokeColor(TEAL);canvas.line(50,41,A4[0]-50,41)
    canvas.setFont('Helvetica',8);canvas.setFillColor(NAVY)
    canvas.drawString(50,27,'TourShield | Helena Gomes e Maria Paula | TP5')
    canvas.drawRightString(A4[0]-50,27,str(doc.page))
pdf=ROOT/'output/pdf/Helena_Gomes_e_Maria_Paula_PB_TP5.PDF'
SimpleDocTemplate(str(pdf),pagesize=A4,leftMargin=50,rightMargin=50,topMargin=45,bottomMargin=55,
                  title='TP5 - Memória Persistente, Nova Ferramenta, tool_use_behavior/tool_choice e Pentest Adversarial',
                  author='Helena Gomes e Maria Paula').build(story,onFirstPage=footer,onLaterPages=footer)
print('PDF gerado:',pdf)
