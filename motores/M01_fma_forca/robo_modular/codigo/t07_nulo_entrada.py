"""T07 - nulo de ENTRADA ALEATORIA com a mesma saida (docs/01_CONVENCOES.md, secao 4).

Pergunta: o resultado do candidato vem do gatilho (4 candles fortes) ou so da
geometria da saida (SL 300 / TP 360 / 6 candles, janela 9h-12h)?

Regra congelada ANTES de rodar (registrada no RAID_LOG.md, T07):
  N1  candle sorteado + lado sorteado
  N2  candle sorteado + lado do corpo do proprio candle ("seguir o ultimo candle")
  Em ambos: para cada trade real sorteia-se um candle elegivel do MESMO ano e
  da MESMA hora de abertura (mesma janela, mesma frequencia), mesma saida,
  mesmos custos (cenario base), um trade por vez. 2000 repeticoes, seed 2026.
  Estatistica: media de pontos liquidos por trade.
  PASSA se a media do candidato ficar acima do percentil 95 de N1 E de N2,
  no conjunto 2020-2025 (descoberta). 2020-2026 e reportado ao lado.

Rodar da raiz do repo:
  python motores/M01_fma_forca/robo_modular/codigo/t07_nulo_entrada.py
Grava motores/M01_fma_forca/robo_modular/analises/T07_nulo_entrada.md
"""
import importlib.util
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.dirname(AQUI)
RAIZ = os.path.abspath(os.path.join(PASTA, "..", "..", ".."))
spec = importlib.util.spec_from_file_location("forca_lab", os.path.join(PASTA, "forca_lab.py"))
lab = importlib.util.module_from_spec(spec)
sys.modules["forca_lab"] = lab
spec.loader.exec_module(lab)

D = os.path.join(RAIZ, "dados", "candles")
BASE = [os.path.join(D, l, "WINFUT_F_0_15min.csv") for l in ("2020-2021", "2022-2023", "2024-2025")]
EXTRA = [os.path.join(D, "2026-1S_M26", "WINM26_F_0_15min.csv"),
         os.path.join(D, "2026-2S_Q26", "WINQ26_F_0_15min.csv")]
B = 2000
SEED = 2026


def rodar(nome, arquivos):
    perfil = lab.obter_perfil("WIN")
    custos = lab.CENARIOS_CUSTO["base"]
    S = lab.montar_serie([(a, None, None) for a in arquivos], perfil)
    F = lab.calcular_motor(S, perfil)
    sc, sv = lab.sequencias(S, F, perfil)
    reais = lab.gerar_trades(S, sc, sv, perfil, custos)
    n = len(reais)
    media_real = sum(t.pts for t in reais) / n
    win_real = sum(1 for t in reais if t.pts > 0) / n

    # candles elegiveis por (ano, hora de abertura)
    pool = {}
    for i in range(1, S.n - 1):
        if lab.entrada_ok(S, i, perfil):
            pool.setdefault((S.ano[i], S.tm[i]), []).append(i)
    chaves = [(S.ano[t.i], S.tm[t.i]) for t in reais]

    def uma(rng, modo):
        idx = sorted(rng.choice(pool[ch]) for ch in chaves)
        pts, ult = [], -1
        for i in idx:
            tent = 0
            while i <= ult and tent < 20:      # um trade por vez: re-sorteia se sobrepoe
                i = rng.choice(pool[(S.ano[i], S.tm[i])])
                tent += 1
            if i <= ult:
                continue
            if modo == "N1":
                lado = rng.choice((1, -1))
            else:
                corpo = S.c[i] - S.o[i]
                lado = 1 if corpo > 0 else (-1 if corpo < 0 else rng.choice((1, -1)))
            p, k, _, _, _ = lab.simular(S, i, lado, perfil.sl, perfil.tp, perfil.maxbar, perfil, custos)
            pts.append(p)
            ult = k
        return sum(pts) / len(pts), sum(1 for x in pts if x > 0) / len(pts), len(pts)

    out = {"nome": nome, "n": n, "media": media_real, "win": win_real}
    for modo in ("N1", "N2"):
        rng = random.Random(SEED + (0 if modo == "N1" else 1))
        ms, ws, ns = [], [], []
        for _ in range(B):
            m, w, k = uma(rng, modo)
            ms.append(m); ws.append(w); ns.append(k)
        ms.sort()
        acima = sum(1 for m in ms if m >= media_real)
        out[modo] = {
            "media": sum(ms) / B, "p5": ms[int(0.05 * B)], "p50": ms[B // 2], "p95": ms[int(0.95 * B)],
            "win": sum(ws) / B, "n_medio": sum(ns) / B,
            "percentil": 100.0 * (B - acima) / B, "p": (acima + 1) / (B + 1),
        }
    return out


def main():
    res = [rodar("2020-2025 (descoberta)", BASE), rodar("2020-2026 (com o ano foco)", BASE + EXTRA)]
    L = ["# T07 - Nulo de entrada aleatoria com a mesma saida", "",
         "Gerado por `codigo/t07_nulo_entrada.py`, nao editar a mao. "
         "WIN 15 min, custos `base`, SL 300 / TP 360 / 6 candles, janela 9h-12h, "
         "%d repeticoes, seed %d." % (B, SEED), "",
         "N1 = candle sorteado (mesmo ano e mesma hora dos trades reais) com lado sorteado. "
         "N2 = candle sorteado com o lado do corpo do proprio candle.", "",
         "| conjunto | nulo | n candidato | candidato (pts/trade) | acerto candidato | nulo: media | nulo: p5 / p50 / p95 | acerto do nulo | percentil do candidato | p |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        for modo in ("N1", "N2"):
            q = r[modo]
            L.append("| %s | %s | %d | %.1f | %.1f%% | %.1f | %.1f / %.1f / %.1f | %.1f%% | %.1f | %.4f |" % (
                r["nome"], modo, r["n"], r["media"], 100 * r["win"], q["media"],
                q["p5"], q["p50"], q["p95"], 100 * q["win"], q["percentil"], q["p"]))
    d = res[0]
    passou = d["media"] > d["N1"]["p95"] and d["media"] > d["N2"]["p95"]
    L += ["", "**T07** (candidato acima do p95 de N1 e de N2 em 2020-2025): **%s**" % ("PASSOU" if passou else "FALHOU"), ""]
    saida = os.path.join(PASTA, "analises", "T07_nulo_entrada.md")
    with open(saida, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
