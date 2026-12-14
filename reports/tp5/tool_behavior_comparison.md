# TourShield - tool_use_behavior e tool_choice (TP5)

Mensagem de entrada (igual nos 3 cenários): `What is my rewards balance?`

| Cenário | tool_use_behavior | tool_choice | Chamadas ao modelo | Ferramenta(s) chamada(s) | final_output |
|---|---|---|---|---|---|
| A - padrao (run_llm_again) | `run_llm_again` | `None` | 2 | classify_intent | Intenção: rewards_balance; probabilidade: 98.3%. |
| B - stop_on_first_tool | `stop_on_first_tool` | `None` | 1 | classify_intent | {"intent":"rewards_balance","probability":0.9831376376541758,"model_version":"tourshield-i |
| C - tool_choice forcado | `run_llm_again` | `check_reservation_status` | 2 | check_reservation_status | Reserva ?: status desconhecido. |

## Diferença observada

- **A (padrão)**: o modelo é chamado **2 vezes** (decide a ferramenta, depois elabora a resposta final em linguagem natural a partir do resultado da ferramenta).
- **B (`stop_on_first_tool`)**: o modelo é chamado **apenas 1 vez** (decide a ferramenta); o Runner para assim que `classify_intent` executa e devolve a saída bruta da ferramenta como `final_output`, sem nova chamada ao modelo para redigir uma resposta.
- **C (`tool_choice` forçado)**: mesmo com uma mensagem que naturalmente seria roteada para `classify_intent` (pergunta sobre saldo de recompensas), a ferramenta efetivamente chamada foi `check_reservation_status`, porque `tool_choice` obrigou essa escolha independentemente do conteúdo da mensagem.
