"""Fechamento do Projeto de Bloco: PDF único consolidando TP1-TP5, com aviso sobre o TP5
e link para a pasta do Google Drive com o material completo."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parents[1]
repository='https://github.com/lenagomesz/tourshield-api-pb-tp1'
branch=repository+'/tree/tp4-classifier-agent'
drive='https://drive.google.com/drive/folders/1FwdLW6P0i3JsP7SRl2F9AhWecSy_h3-i?usp=sharing'
NAVY,TEAL,LIGHT=[colors.HexColor(x) for x in ['#12334A','#16898C','#EAF3F5']]
styles=getSampleStyleSheet()
for name,font,size,lead,color in [
    ('TitleTS','Helvetica-Bold',30,35,NAVY),('SubTS','Helvetica',15,21,TEAL),
    ('AuthorsTS','Helvetica-Bold',17,25,NAVY),('BodyTS','Helvetica',10,15,NAVY),
    ('SmallTS','Helvetica',8,11,NAVY),('H1TS','Helvetica-Bold',20,25,NAVY),
    ('H2TS','Helvetica-Bold',12,17,TEAL),('WarnTS','Helvetica-Bold',10,15,colors.HexColor('#8A1F11'))]:
    styles.add(ParagraphStyle(name=name,fontName=font,fontSize=size,leading=lead,
                            textColor=color,spaceAfter=9))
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

story.append(Spacer(1,35))
p('TOURSHIELD','TitleTS')
p('API de Turismo e Reservas','SubTS')
p('Projeto de Bloco - Fechamento (TP1 a TP5)','H1TS')
story.append(Spacer(1,20))
p('Helena Gomes','AuthorsTS')
p('Maria Paula','AuthorsTS')
p('Projeto de Bloco: Análise e Segurança de Agentes de IA [26E3_5]')
p('16 de dezembro de 2026')
story.append(Spacer(1,15))
p(f'<b>Repositório (código-fonte completo, TP1 a TP5):</b> <link href="{repository}" color="#16898C">{repository}</link>')
p(f'<b>Branch de entrega:</b> <link href="{branch}" color="#16898C">{branch}</link>')
p(f'<b>Pasta do Google Drive (material completo da entrega):</b> <link href="{drive}" color="#16898C">{drive}</link>')
page()

title(1,'Aviso sobre o TP5')
p('A submissão do arquivo do TP5 no Moodle, após o prazo de entrega, não foi aceita pela '
  'plataforma — o sistema não permitiu o envio do arquivo fora da janela de prazo. Por esse '
  'motivo, esta dupla não recebeu nenhum feedback do professor sobre o TP5 antes desta entrega '
  'final, diferente do que ocorreu nos TPs anteriores (TP1 a TP4), todos corrigidos com '
  'feedback recebido e incorporado nas etapas seguintes.','WarnTS')
p('O TP5 foi desenvolvido e documentado com o mesmo rigor técnico dos TPs anteriores — testado '
  'de ponta a ponta (85 testes de segurança aprovados, instalação e execução verificadas do '
  'zero a partir do pacote entregue) — mas sem a oportunidade de revisão e ajuste a partir de um '
  'feedback formal do professor, já que a janela de reenvio no Moodle estava fechada no momento '
  'em que o arquivo ficou pronto. As lacunas conhecidas e já documentadas com transparência no '
  'próprio relatório do TP5 (uso de jwt_tool/Nmap/Kiterunner/Burp Suite no formato literal, '
  'ausência de relatório do colega sobre o TourShield, e a demonstração com modelo de linguagem '
  'real pendente de uma chave de API) são descritas em detalhe no PDF do TP5 e no repositório, '
  'sem terem sido confrontadas com uma avaliação do professor antes desta entrega.')
page()

title(2,'Resumo das cinco etapas')
rows=[['Etapa','Entregável principal','PDF'],
 ['TP1','Domínio do sistema, EDA exploratória, API FastAPI autenticada, DFD e análise CIA.','Helena_Gomes_PB_TP1.PDF'],
 ['TP2','Análise estatística completa (heatmap, teste de hipótese), controles OWASP Top 10 e auditoria ZAP.','Helena_Gomes_PB_TP2.PDF'],
 ['TP3','Pipeline de regressão, suíte de testes de segurança, CI no GitHub Actions e plano para a fase preditiva.','Helena_Gomes_PB_TP3.PDF'],
 ['TP4','Classificador de intenções (TF-IDF + GridSearchCV), endpoint /classify, agente com Agent/Runner/function_tool e avaliação defensiva local.','helena_gomes_PB_TP4.PDF'],
 ['TP5','Memória persistente (SQLiteSession), nova ferramenta tipada, tool_use_behavior/tool_choice, e pentest adversarial contra a API de um colega (EduBot Analytics), com 3 vulnerabilidades confirmadas e documentadas.','Helena_Gomes_e_Maria_Paula_PB_TP5.PDF']]
table(rows,[35,350,110],small=True)
p('Todos os PDFs individuais, o código-fonte completo e as evidências brutas (JSON, XML, '
  'notebooks, figuras) estão no repositório do GitHub acima e também replicados na pasta do '
  'Google Drive indicada na capa deste documento.')

title(3,'Verificação técnica final')
p('Antes desta entrega, o pacote completo (TP1 a TP5) foi extraído de forma independente, as '
  'dependências foram instaladas do zero em um ambiente novo (requirements-lock.txt) e a suíte '
  'completa de testes automatizados foi executada, com resultado: <b>85 de 85 testes '
  'aprovados, 0 falhas, 0 erros</b>. A API também foi iniciada com uvicorn e verificada '
  'manualmente nas rotas /health (200), /docs (200) e /predict sem token (401, comportamento '
  'de autenticação correto).')

def footer(canvas,doc):
    canvas.setStrokeColor(TEAL);canvas.line(50,41,A4[0]-50,41)
    canvas.setFont('Helvetica',8);canvas.setFillColor(NAVY)
    canvas.drawString(50,27,'TourShield | Helena Gomes e Maria Paula | Projeto de Bloco')
    canvas.drawRightString(A4[0]-50,27,str(doc.page))
pdf=ROOT/'output/pdf/Helena_Gomes_e_Maria_Paula_PB.PDF'
SimpleDocTemplate(str(pdf),pagesize=A4,leftMargin=50,rightMargin=50,topMargin=45,bottomMargin=55,
                  title='Projeto de Bloco - Fechamento (TP1 a TP5)',
                  author='Helena Gomes e Maria Paula').build(story,onFirstPage=footer,onLaterPages=footer)
print('PDF gerado:',pdf)
