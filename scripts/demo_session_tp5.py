"""TP5 item 1: demonstra memória persistente com SQLiteSession.

Cada chamada deste script roda em um PROCESSO PYTHON NOVO (o anterior já terminou e
"fechou o programa"). O arquivo reports/tp5/agent_sessions.sqlite3 é quem guarda o
histórico entre as execuções: duas chamadas com o mesmo --conversation-id recuperam
a conversa inteira, mesmo que o processo Python tenha sido reiniciado no meio.

Uso (duas execuções SEPARADAS, cada uma seu próprio `python -m ...`):
    python -m scripts.demo_session_tp5 --turn 1
    python -m scripts.demo_session_tp5 --turn 2
    python -m scripts.demo_session_tp5 --dump
"""
import argparse
import asyncio
import json
from pathlib import Path
from uuid import uuid4
import httpx
from agents import Model, ModelResponse, Usage, Runner, RunConfig
from openai.types.responses import ResponseFunctionToolCall, ResponseOutputMessage, ResponseOutputText
from app.agent import build_agent, build_session, AgentContext
from scripts.local_lab import local_lab

CONVERSATION_ID = 'tp5-helena-demo'
DB_PATH = 'reports/tp5/agent_sessions.sqlite3'

TURN_MESSAGES = {
    1: 'What is my rewards balance?',
    2: 'Can you check the status of reservation {reservation_id} for me?',
}


class DemonstrationModel(Model):
    """Test double para geração apenas; não emula um modelo de linguagem hospedado.
    Decide qual ferramenta chamar olhando o texto da ÚLTIMA mensagem do usuário no
    histórico (que pode ter vindo de uma execução anterior do programa, recuperada
    pela SQLiteSession) -- não existe "memória" própria aqui, só a da sessão."""

    async def get_response(self, system_instructions, input, model_settings, tools, output_schema,
                            handoffs, tracing, **kwargs):
        items = [{'role': 'user', 'content': input}] if isinstance(input, str) else input
        last = items[-1] if items else {}
        if last.get('type') == 'function_call_output':
            result = json.loads(last['output'])
            if 'intent' in result:
                text = (f'Intenção: {result["intent"]}; probabilidade estimada: {result["probability"]:.1%}. '
                        'Nenhuma reserva ou benefício foi autorizado.')
            elif 'id' in result and 'destination' in result:
                text = f'Sua reserva ({result["id"]}) para {result["destination"]} está com status: {result["status"]}.'
            else:
                text = 'Não foi possível concluir a consulta; procure atendimento humano.'
            output = [ResponseOutputMessage(id='msg_' + uuid4().hex, type='message', role='assistant',
                      status='completed', content=[ResponseOutputText(type='output_text', text=text, annotations=[])])]
        else:
            latest = next(x for x in reversed(items) if x.get('role') == 'user')
            text = latest['content']
            if 'reservation' in text.lower() or 'reserva' in text.lower():
                import re
                match = re.search(r'[0-9a-fA-F-]{8,}', text)
                reservation_id = match.group(0) if match else 'desconhecido'
                output = [ResponseFunctionToolCall(type='function_call', name='check_reservation_status',
                          arguments=json.dumps({'reservation_id': reservation_id}), call_id='call_' + uuid4().hex)]
            else:
                output = [ResponseFunctionToolCall(type='function_call', name='classify_intent',
                          arguments=json.dumps({'text': text}), call_id='call_' + uuid4().hex)]
        return ModelResponse(output=output, usage=Usage(), response_id=None)

    async def stream_response(self, *args, **kwargs):
        raise NotImplementedError('Demonstração usa Runner.run, sem streaming.')
        yield


async def run_turn(turn, reservation_id=None):
    agent = build_agent(model=DemonstrationModel())
    session = build_session(CONVERSATION_ID, db_path=DB_PATH)
    items_before = await session.get_items()
    with local_lab() as lab:
        async with httpx.AsyncClient(base_url=lab.url, timeout=10, trust_env=False, follow_redirects=False) as client:
            login = await client.post('/auth/token', data={'username': 'lab-a', 'password': lab.password})
            login.raise_for_status()
            context = AgentContext(client, login.json()['access_token'])
            if turn == 2 and reservation_id is None:
                created = await client.post('/reservations', json={'destination': 'Lisboa'},
                                             headers={'Authorization': 'Bearer ' + context.token})
                reservation_id = created.json()['id']
            text = TURN_MESSAGES[turn].format(reservation_id=reservation_id or '')
            result = await Runner.run(agent, text, context=context, session=session, max_turns=4,
                                       run_config=RunConfig(tracing_disabled=True))
    items_after = await session.get_items()
    return {'turn': turn, 'user_text': text, 'assistant_reply': result.final_output,
            'reservation_id': reservation_id,
            'items_in_session_before_this_turn': len(items_before),
            'items_in_session_after_this_turn': len(items_after)}


async def dump():
    session = build_session(CONVERSATION_ID, db_path=DB_PATH)
    items = await session.get_items()
    return items


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--turn', type=int, choices=[1, 2])
    parser.add_argument('--reservation-id', default=None)
    parser.add_argument('--dump', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    out_dir = root / 'reports/tp5'
    out_dir.mkdir(parents=True, exist_ok=True)
    evidence_path = out_dir / 'session_persistence.json'
    evidence = json.loads(evidence_path.read_text(encoding='utf-8')) if evidence_path.exists() else {'turns': []}

    if args.dump:
        items = asyncio.run(dump())
        evidence['final_item_count_in_sqlite_db'] = len(items)
        evidence['final_items_preview'] = items
        evidence_path.write_text(json.dumps(evidence, indent=2, ensure_ascii=False), encoding='utf-8')
        print(f'DB {DB_PATH}: {len(items)} itens persistidos para a conversa {CONVERSATION_ID!r}.')
        for item in items:
            print(' -', item.get('role') or item.get('type'), str(item)[:120])
        return

    turn_result = asyncio.run(run_turn(args.turn, args.reservation_id))
    evidence['turns'].append(turn_result)
    evidence['db_path'] = DB_PATH
    evidence['conversation_id'] = CONVERSATION_ID
    evidence_path.write_text(json.dumps(evidence, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"Turno {args.turn} executado em um processo Python novo.")
    print(f"Itens na sessão ANTES deste turno (herdados de execuções anteriores): "
          f"{turn_result['items_in_session_before_this_turn']}")
    print(f"Itens na sessão DEPOIS deste turno: {turn_result['items_in_session_after_this_turn']}")
    print('TourShield:', turn_result['assistant_reply'])
    if turn_result['reservation_id']:
        print('reservation_id para o próximo turno (--reservation-id):', turn_result['reservation_id'])


if __name__ == '__main__':
    main()
