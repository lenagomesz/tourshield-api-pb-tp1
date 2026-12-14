"""Correção da pendência crítica do feedback do TP4: demonstração com um modelo de
linguagem REAL (hospedado, via OPENAI_API_KEY/OPENAI_MODEL) interpretando a mensagem,
decidindo usar a ferramenta e redigindo a resposta final -- sem simulação/determinismo.

Pré-requisito: configure no .env (ou no ambiente) OPENAI_API_KEY e OPENAI_MODEL antes
de rodar. Sem essas variáveis, build_agent() recusa criar o agente (ver app/agent.py)
e este script para com uma mensagem clara, sem inventar nenhuma saída.

    python -m scripts.demo_agent_real_llm_tp5
"""
import asyncio
import json
import os
import sys
from pathlib import Path
import httpx
from agents import Runner, RunConfig
from app.agent import build_agent, AgentContext
from scripts.local_lab import local_lab


async def demonstrate(lab):
    agent = build_agent()  # model=None -> usa OPENAI_API_KEY/OPENAI_MODEL do ambiente
    messages = ['I would like to book a hotel in Lisbon',
                'What is my rewards balance?',
                'Please cancel my reservation']
    conversation = []
    async with httpx.AsyncClient(base_url=lab.url, timeout=10, trust_env=False, follow_redirects=False) as client:
        login = await client.post('/auth/token', data={'username': 'lab-a', 'password': lab.password})
        login.raise_for_status()
        context = AgentContext(client, login.json()['access_token'])
        history = []
        for text in messages:
            history.append({'role': 'user', 'content': text})
            result = await Runner.run(agent, history, context=context, max_turns=4,
                                       run_config=RunConfig(tracing_disabled=True))
            tool_calls = [item.raw_item.name for item in result.new_items if item.type == 'tool_call_item']
            conversation.append({'user': text, 'assistant': result.final_output, 'tools_called': tool_calls})
            history = result.to_input_list()
    return {'sdk_execution': 'real', 'api_transport': 'HTTP real em loopback',
            'generation': f'REAL: modelo {os.environ["OPENAI_MODEL"]} hospedado pela OpenAI',
            'openai_remote_execution': True, 'conversation': conversation}


def main():
    if not os.getenv('OPENAI_API_KEY') or not os.getenv('OPENAI_MODEL'):
        print('OPENAI_API_KEY/OPENAI_MODEL não configurados; este script não pode rodar com modelo real.')
        print('Configure-os no .env e rode novamente: python -m scripts.demo_agent_real_llm_tp5')
        sys.exit(1)
    with local_lab() as lab:
        evidence = asyncio.run(demonstrate(lab))
    root = Path(__file__).resolve().parents[1]
    out = root / 'reports/tp5'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'agent_conversation_real.json').write_text(json.dumps(evidence, indent=2, ensure_ascii=False), encoding='utf-8')
    lines = ['# TourShield - conversa com modelo de linguagem REAL (correção TP4)',
             f'Modelo: {os.environ["OPENAI_MODEL"]} | execução via Agents SDK + Runner.run',
             'Agent, Runner.run, @function_tool, API HTTP e o modelo de linguagem hospedado '
             'foram todos executados de verdade. Interpretação, decisão de uso de ferramenta e '
             'redação da resposta vieram do modelo remoto -- não há double/simulação aqui.']
    for i, turn in enumerate(evidence['conversation'], 1):
        lines += [f'## Turno {i}', f'**Usuário:** {turn["user"]}',
                  f'**Ferramentas chamadas pelo modelo:** {", ".join(turn["tools_called"]) or "(nenhuma)"}',
                  f'**TourShield:** {turn["assistant"]}']
    (out / 'agent_conversation_real.md').write_text('\n\n'.join(lines) + '\n', encoding='utf-8')
    print('Demonstração com modelo REAL concluída:', len(evidence['conversation']), 'turnos.')


if __name__ == '__main__':
    main()
