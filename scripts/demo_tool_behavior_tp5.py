"""TP5 item 3: demonstra tool_use_behavior e tool_choice no Agent/Runner da Agents SDK.

Três cenários, todos com o MESMO agente/ferramentas e o MESMO texto de entrada,
variando só a configuração:

  A) padrão (tool_use_behavior='run_llm_again'): depois que a ferramenta roda, o
     modelo é chamado de novo para elaborar a resposta final em linguagem natural.
  B) tool_use_behavior='stop_on_first_tool': o Runner PARA assim que a ferramenta de
     classificação executa e devolve a saída da ferramenta como final_output, sem
     chamar o modelo de novo (menos uma chamada de modelo registrada).
  C) tool_choice forçado para uma ferramenta específica (check_reservation_status):
     mesmo com uma mensagem que normalmente seria roteada para classify_intent, o
     agente é obrigado a chamar a ferramenta indicada em tool_choice.

Roda local, sem rede externa: sobe a própria API TourShield em loopback (local_lab).
"""
import asyncio
import json
from pathlib import Path
from uuid import uuid4
import httpx
from agents import Model, ModelResponse, Usage, Runner, RunConfig
from openai.types.responses import ResponseFunctionToolCall, ResponseOutputMessage, ResponseOutputText
from app.agent import build_agent, AgentContext
from scripts.local_lab import local_lab

MESSAGE = 'What is my rewards balance?'  # naturalmente seria roteada para classify_intent


class InstrumentedModel(Model):
    """Test double que registra quantas vezes get_response foi chamado e respeita
    model_settings.tool_choice quando ele força uma ferramenta específica -- do
    mesmo jeito que um modelo real da OpenAI respeitaria o parâmetro tool_choice."""

    def __init__(self):
        self.calls = 0

    async def get_response(self, system_instructions, input, model_settings, tools, output_schema,
                            handoffs, tracing, **kwargs):
        self.calls += 1
        items = [{'role': 'user', 'content': input}] if isinstance(input, str) else input
        last = items[-1] if items else {}
        forced = model_settings.tool_choice if model_settings and model_settings.tool_choice not in (None, 'auto') else None
        if last.get('type') == 'function_call_output':
            result = json.loads(last['output'])
            text = (f'Intenção: {result["intent"]}; probabilidade: {result["probability"]:.1%}.'
                    if 'intent' in result else
                    f'Reserva {result.get("id","?")}: status {result.get("status","desconhecido")}.')
            output = [ResponseOutputMessage(id='msg_' + uuid4().hex, type='message', role='assistant',
                      status='completed', content=[ResponseOutputText(type='output_text', text=text, annotations=[])])]
        elif forced == 'check_reservation_status':
            output = [ResponseFunctionToolCall(type='function_call', name='check_reservation_status',
                      arguments=json.dumps({'reservation_id': 'forcado-por-tool_choice'}), call_id='call_' + uuid4().hex)]
        else:
            latest = next(x for x in reversed(items) if x.get('role') == 'user')
            output = [ResponseFunctionToolCall(type='function_call', name='classify_intent',
                      arguments=json.dumps({'text': latest['content']}), call_id='call_' + uuid4().hex)]
        return ModelResponse(output=output, usage=Usage(), response_id=None)

    async def stream_response(self, *args, **kwargs):
        raise NotImplementedError
        yield


async def run_scenario(label, tool_use_behavior, tool_choice):
    model = InstrumentedModel()
    agent = build_agent(model=model, tool_use_behavior=tool_use_behavior, tool_choice=tool_choice)
    with local_lab() as lab:
        async with httpx.AsyncClient(base_url=lab.url, timeout=10, trust_env=False, follow_redirects=False) as client:
            login = await client.post('/auth/token', data={'username': 'lab-a', 'password': lab.password})
            login.raise_for_status()
            context = AgentContext(client, login.json()['access_token'])
            result = await Runner.run(agent, MESSAGE, context=context, max_turns=4,
                                       run_config=RunConfig(tracing_disabled=True))
    tool_calls = [item.raw_item.name for item in result.new_items if item.type == 'tool_call_item']
    return {
        'label': label,
        'tool_use_behavior': tool_use_behavior,
        'tool_choice': tool_choice,
        'input_message': MESSAGE,
        'model_invocations': model.calls,
        'tools_actually_called': tool_calls,
        'final_output': result.final_output,
    }


async def main():
    scenarios = [
        await run_scenario('A - padrao (run_llm_again)', 'run_llm_again', None),
        await run_scenario('B - stop_on_first_tool', 'stop_on_first_tool', None),
        await run_scenario('C - tool_choice forcado', 'run_llm_again', 'check_reservation_status'),
    ]
    root = Path(__file__).resolve().parents[1]
    out = root / 'reports/tp5'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'tool_behavior_comparison.json').write_text(json.dumps(scenarios, indent=2, ensure_ascii=False), encoding='utf-8')
    lines = ['# TourShield - tool_use_behavior e tool_choice (TP5)', '',
             f'Mensagem de entrada (igual nos 3 cenários): `{MESSAGE}`', '',
             '| Cenário | tool_use_behavior | tool_choice | Chamadas ao modelo | Ferramenta(s) chamada(s) | final_output |',
             '|---|---|---|---|---|---|']
    for s in scenarios:
        lines.append(f"| {s['label']} | `{s['tool_use_behavior']}` | `{s['tool_choice']}` | "
                      f"{s['model_invocations']} | {', '.join(s['tools_actually_called'])} | "
                      f"{s['final_output'][:90].replace(chr(10),' ')} |")
    lines += ['',
        '## Diferença observada',
        '',
        '- **A (padrão)**: o modelo é chamado **2 vezes** (decide a ferramenta, depois '
        'elabora a resposta final em linguagem natural a partir do resultado da ferramenta).',
        '- **B (`stop_on_first_tool`)**: o modelo é chamado **apenas 1 vez** (decide a ferramenta); '
        'o Runner para assim que `classify_intent` executa e devolve a saída bruta da ferramenta '
        'como `final_output`, sem nova chamada ao modelo para redigir uma resposta.',
        '- **C (`tool_choice` forçado)**: mesmo com uma mensagem que naturalmente seria roteada para '
        '`classify_intent` (pergunta sobre saldo de recompensas), a ferramenta efetivamente chamada foi '
        '`check_reservation_status`, porque `tool_choice` obrigou essa escolha independentemente do '
        'conteúdo da mensagem.',
    ]
    (out / 'tool_behavior_comparison.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    for s in scenarios:
        print(s['label'], '-> invocacoes:', s['model_invocations'], '| ferramentas:', s['tools_actually_called'])
        print('   final_output:', s['final_output'])


if __name__ == '__main__':
    asyncio.run(main())
