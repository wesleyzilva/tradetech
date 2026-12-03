"""T13 - a mesma regra em outros tempos graficos e em periodo anterior (WIN).

Pergunta: a regra de 4 candles fortes aparece fora do 15 min de 2020-2025,
onde foi escolhida? (replicacao; docs/01_CONVENCOES.md, secao 2, passo 4)

Regra congelada ANTES de rodar (RAID_LOG.md, T13). Nada e reajustado por tempo grafico:
  - 4 candles fortes seguidos (F >= 70, media de volume 20), janela 9h-12h, 6 candles no maximo;
  - stop = (300 / 346) x range mediano do tempo grafico, arredondado ao tick; alvo = 1,2 x stop
    (346 e o range mediano do 15 min; o range mediano e o do conjunto inteiro de cada linha);
  - custos `base`; serie padrao WINFUT (nunca _alt);
  - nulo N1: candle e lado sorteados, mesmo ano e mesma hora dos trades reais, mesma saida, 1000 repeticoes.
  REPLICA numa linha se: n >= 30, media com custo > 0 e media acima do p95 do nulo.
  Linhas com n < 30 ficam como "amostra insuficiente".
  Independentes do 15 min de 2020-2025: 30 e 60 min de 2014-2019 e 20 min de 2018-2019.

Rodar da raiz do repo:
  python motores/M01_fma_forca/robo_modular/codigo/t13_tempos_graficos.py
Grava motores/M01_fma_forca/robo_modular/analises/T13_tempos_graficos.md
"""
import importlib.util
import os
import random
import sys
from dataclasses import replace

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.dirname(AQUI)
RAIZ = os.path.abspath(os.path.join(PASTA, "..", "..", ".."))
spec = importlib.util.spec_from_file_location("forca_lab", os.path.join(PASTA, "forca_lab.py"))
lab = importlib.util.module_from_spec(spec)
sys.modules["forca_lab"] = lab
spec.loader.exec_module(lab)

D = os.path.join(RAIZ, "dados", "candles")
B = 1000
SEED = 2026
RANGE_15 = 346.0

# (rotulo, minutos, lotes, independente do 15 min 2020-2025?)
LINHAS = [
    ("15 min 2020-2025 (referencia)", 15, ["2020-2021", "2022-2023", "2024-2025"], False),
    ("5 min 2024-2025", 5, ["2024-2025"], False),
    ("10 min 2022-2025", 10, ["2022-2023", "2024-2025"], False),
    ("20 min 2020-2025", 20, ["2020-2021", "2022-2023", "2024-2025"], False),
    ("30 min 2020-2025", 30, ["2020-2021", "2022-2023", "2024-2025"], False),
    ("60 min 2020-2025", 60, ["2020-2021", "2022-2023", "2024-2025"], False),
    ("20 min 2018-2019", 20, ["2018-2019"], True),
    ("30 min 2014-2019", 30, ["2014-2015", "2016-2017", "2018-2019"], True),
    ("60 min 2014-2019", 60, ["2014-2015", "2016-2017", "2018-2019"], True),
]


def rodar(rotulo, minutos, lotes, indep):
    arqs = [os.path.join(D, l, "WINFUT_F_0_%dmin.csv" % minutos) for l in lotes]
    perfil = replace(lab.obter_perfil("WIN"), barra_min=minutos)
    S = lab.montar_serie([(a, None, None) for a in arqs], perfil)
    diag = lab.diagnostico(S, perfil)
    rng_med = float(diag["range_mediano_pts"])
    sl = lab._arred_tick(300.0 / RANGE_15 * rng_med, perfil.tick)
    tp = lab._arred_tick(1.2 * sl, perfil.tick)
    perfil = replace(perfil, sl=sl, tp=tp)
    custos = lab.CENARIOS_CUSTO["base"]
    F = lab.calcular_motor(S, perfil)
    sc, sv = lab.sequencias(S, F, perfil)
    reais = lab.gerar_trades(S, sc, sv, perfil, custos)
    anos = lab.anos_de_dados(S)
    r = dict(rotulo=rotulo, indep=indep, candles=S.n, anos=anos, rng=rng_med, sl=sl, tp=tp, n=len(reais))
    if not reais:
        return r
    n = len(reais)
    r["media"] = sum(t.pts for t in reais) / n
    r["win"] = 100.0 * sum(1 for t in reais if t.pts > 0) / n
    g = sum(t.pts for t in reais if t.pts > 0)
    p = -sum(t.pts for t in reais if t.pts < 0)
    r["pf"] = g / p if p > 0 else float("inf")
    r["total"] = sum(t.pts for t in reais)
    pool = {}
    for i in range(1, S.n - 1):
        if lab.entrada_ok(S, i, perfil):
            pool.setdefault((S.ano[i], S.tm[i]), []).append(i)
    chaves = [(S.ano[t.i], S.tm[t.i]) for t in reais]
    rng = random.Random(SEED)
    ms = []
    for _ in range(B):
        idx = sorted(rng.choice(pool[ch]) for ch in chaves)
        pts, ult = [], -1
        for i in idx:
            tent = 0
            while i <= ult and tent < 20:
                i = rng.choice(pool[(S.ano[i], S.tm[i])])
                tent += 1
            if i <= ult:
                continue
            x, k, _, _, _ = lab.simular(S, i, rng.choice((1, -1)), sl, tp, perfil.maxbar, perfil, custos)
            pts.append(x)
            ult = k
        ms.append(sum(pts) / len(pts))
    ms.sort()
    r["nulo_media"] = sum(ms) / B
    r["nulo_p95"] = ms[int(0.95 * B)]
    r["percentil"] = 100.0 * sum(1 for m in ms if m < r["media"]) / B
    return r


def veredito(r):
    if r["n"] < 30:
        return "amostra insuficiente"
    return "REPLICA" if (r["media"] > 0 and r["media"] > r["nulo_p95"]) else "NAO REPLICA"


def main():
    res = [rodar(*l) for l in LINHAS]
    L = ["# T13 - A mesma regra em outros tempos graficos e em periodo anterior", "",
         "Gerado por `codigo/t13_tempos_graficos.py`, nao editar a mao. WIN (serie padrao WINFUT), "
         "custos `base`, 4 candles fortes, janela 9h-12h, 6 candles, stop = 300/346 x range mediano, "
         "alvo = 1,2 x stop. Nulo: candle e lado sorteados, %d repeticoes, seed %d." % (B, SEED), "",
         "| conjunto | independente? | anos | range mediano | stop / alvo | trades | por ano | pts/trade | acerto | PF | total (pts) | nulo: media / p95 | percentil | veredito |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        if r["n"] == 0:
            L.append("| %s | %s | %.2f | %.0f | %.0f / %.0f | 0 | 0 | - | - | - | - | - | - | sem sinal |" % (
                r["rotulo"], "sim" if r["indep"] else "nao", r["anos"], r["rng"], r["sl"], r["tp"]))
            continue
        L.append("| %s | %s | %.2f | %.0f | %.0f / %.0f | %d | %.1f | %.1f | %.1f%% | %.2f | %.0f | %.1f / %.1f | %.1f | %s |" % (
            r["rotulo"], "sim" if r["indep"] else "nao", r["anos"], r["rng"], r["sl"], r["tp"], r["n"],
            r["n"] / r["anos"], r["media"], r["win"], r["pf"], r["total"],
            r["nulo_media"], r["nulo_p95"], r["percentil"], veredito(r)))
    L.append("")
    saida = os.path.join(PASTA, "analises", "T13_tempos_graficos.md")
    with open(saida, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
