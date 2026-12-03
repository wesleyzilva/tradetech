# T07 - Nulo de entrada aleatoria com a mesma saida

Gerado por `codigo/t07_nulo_entrada.py`, nao editar a mao. WIN 15 min, custos `base`, SL 300 / TP 360 / 6 candles, janela 9h-12h, 2000 repeticoes, seed 2026.

N1 = candle sorteado (mesmo ano e mesma hora dos trades reais) com lado sorteado. N2 = candle sorteado com o lado do corpo do proprio candle.

| conjunto | nulo | n candidato | candidato (pts/trade) | acerto candidato | nulo: media | nulo: p5 / p50 / p95 | acerto do nulo | percentil do candidato | p |
|---|---|---|---|---|---|---|---|---|---|
| 2020-2025 (descoberta) | N1 | 94 | 63.8 | 58.5% | -27.1 | -88.0 / -27.5 / 32.2 | 43.3% | 99.4 | 0.0065 |
| 2020-2025 (descoberta) | N2 | 94 | 63.8 | 58.5% | -25.4 | -85.0 / -25.7 / 33.1 | 43.4% | 99.2 | 0.0085 |
| 2020-2026 (com o ano foco) | N1 | 102 | 53.8 | 56.9% | -28.1 | -85.4 / -27.4 / 29.0 | 43.2% | 99.4 | 0.0065 |
| 2020-2026 (com o ano foco) | N2 | 102 | 53.8 | 56.9% | -25.7 | -81.5 / -24.6 / 28.6 | 43.4% | 98.9 | 0.0115 |

**T07** (candidato acima do p95 de N1 e de N2 em 2020-2025): **PASSOU**
