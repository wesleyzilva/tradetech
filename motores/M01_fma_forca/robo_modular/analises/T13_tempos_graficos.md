# T13 - A mesma regra em outros tempos graficos e em periodo anterior

Gerado por `codigo/t13_tempos_graficos.py`, nao editar a mao. WIN (serie padrao WINFUT), custos `base`, 4 candles fortes, janela 9h-12h, 6 candles, stop = 300/346 x range mediano, alvo = 1,2 x stop. Nulo: candle e lado sorteados, 1000 repeticoes, seed 2026.

| conjunto | independente? | anos | range mediano | stop / alvo | trades | por ano | pts/trade | acerto | PF | total (pts) | nulo: media / p95 | percentil | veredito |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15 min 2020-2025 (referencia) | nao | 5.16 | 346 | 300 / 360 | 94 | 18.2 | 63.8 | 58.5% | 1.55 | 5996 | -27.5 / 32.0 | 99.1 | REPLICA |
| 5 min 2024-2025 | nao | 1.53 | 146 | 125 / 150 | 72 | 47.0 | -1.5 | 48.6% | 0.98 | -105 | -21.1 / 14.7 | 83.7 | NAO REPLICA |
| 10 min 2022-2025 | nao | 3.33 | 235 | 205 / 245 | 100 | 30.0 | -5.8 | 47.0% | 0.95 | -575 | -28.8 / 16.9 | 80.6 | NAO REPLICA |
| 20 min 2020-2025 | nao | 5.99 | 426 | 370 / 445 | 77 | 12.8 | -48.1 | 41.6% | 0.76 | -3703 | -24.3 / 58.3 | 31.3 | NAO REPLICA |
| 30 min 2020-2025 | nao | 5.99 | 530 | 460 / 550 | 11 | 1.8 | -43.5 | 54.5% | 0.80 | -478 | -16.8 / 187.7 | 41.5 | amostra insuficiente |
| 60 min 2020-2025 | nao | 5.99 | 738 | 640 / 770 | 0 | 0 | - | - | - | - | - | - | sem sinal |
| 20 min 2018-2019 | sim | 1.49 | 465 | 405 / 485 | 10 | 6.7 | 134.8 | 60.0% | 2.15 | 1348 | -9.9 / 192.9 | 86.9 | amostra insuficiente |
| 30 min 2014-2019 | sim | 5.99 | 531 | 460 / 550 | 1 | 0.2 | -6.0 | 0.0% | 0.00 | -6 | -14.5 / 545.0 | 52.7 | amostra insuficiente |
| 60 min 2014-2019 | sim | 5.99 | 756 | 655 / 785 | 0 | 0 | - | - | - | - | - | - | sem sinal |
