"""
Rede bayesiana para diagnóstico de um farol de bicicleta movido a dínamo.

Variáveis
  Str : condição da rua            (dry, wet, snow_covered)
  Flw : volante do dínamo gasto    (t/f)
  R   : dínamo deslizando          (t/f)
  V   : dínamo mostra tensão       (t/f)
  B   : lâmpada ok                 (t/f)
  K   : cabo ok                    (t/f)
  Li  : luz ligada                 (t/f)

Estrutura (pais de cada nó)
  Str, Flw, B, K  -> sem pais (independentes aos pares)
  R   <- Str, Flw
  V   <- R
  Li  <- V, B, K

A inferência é feita por enumeração da distribuição conjunta, sem
bibliotecas externas, para deixar cada passo do cálculo visível.
"""

from itertools import product

T, F = True, False
BOOL = (T, F)
RUA = ("dry", "wet", "snow_covered")

# ---------------------------------------------------------------------------
# CPTs (valores plausíveis escolhidos livremente — item (c))
# ---------------------------------------------------------------------------

# P(Str): na maior parte do tempo a rua está seca; neve é rara.
P_Str = {"dry": 0.70, "wet": 0.25, "snow_covered": 0.05}

# P(Flw = t): volante do dínamo desgastado.
P_Flw = 0.10

# P(B = t): lâmpada ok.  P(K = t): cabo ok.
P_B = 0.99
P_K = 0.995

# P(R = t | Str, Flw): o dínamo desliza mais com rua molhada/neve
# e quando o volante está gasto.
P_R = {
    ("dry", T): 0.30, ("dry", F): 0.05,
    ("wet", T): 0.60, ("wet", F): 0.15,
    ("snow_covered", T): 0.95, ("snow_covered", F): 0.70,
}

# P(V = t | R): se o dínamo desliza, quase não gera tensão.
P_V = {T: 0.10, F: 0.99}

# P(Li = t | V, B, K): tabela dada no enunciado.
P_Li = {
    (T, T, T): 0.99,
    (T, T, F): 0.01,
    (T, F, T): 0.01,
    (T, F, F): 0.001,
    (F, T, T): 0.3,
    (F, T, F): 0.005,
    (F, F, T): 0.005,
    (F, F, F): 0.0,
}

VARS = ("Str", "Flw", "R", "V", "B", "K", "Li")
DOMINIO = {"Str": RUA, "Flw": BOOL, "R": BOOL, "V": BOOL,
           "B": BOOL, "K": BOOL, "Li": BOOL}


def bern(p_true, valor):
    """P(X = valor) dado P(X = t)."""
    return p_true if valor else 1.0 - p_true


def conjunta(e):
    """P(Str, Flw, R, V, B, K, Li) pela regra da cadeia da rede."""
    return (P_Str[e["Str"]]
            * bern(P_Flw, e["Flw"])
            * bern(P_R[(e["Str"], e["Flw"])], e["R"])
            * bern(P_V[e["R"]], e["V"])
            * bern(P_B, e["B"])
            * bern(P_K, e["K"])
            * bern(P_Li[(e["V"], e["B"], e["K"])], e["Li"]))


def todos_eventos():
    for valores in product(*(DOMINIO[v] for v in VARS)):
        yield dict(zip(VARS, valores))


def prob(consulta, evidencia=None):
    """P(consulta | evidencia) por enumeração. Ambos são dicts {var: valor}."""
    evidencia = evidencia or {}
    num = den = 0.0
    for e in todos_eventos():
        if any(e[k] != v for k, v in evidencia.items()):
            continue
        p = conjunta(e)
        den += p
        if all(e[k] == v for k, v in consulta.items()):
            num += p
    return num / den


def fmt(b):
    return "t" if b else "f"


def main():
    total = sum(conjunta(e) for e in todos_eventos())
    print(f"Soma da conjunta = {total:.6f}  (deve ser 1)\n")

    # ------------------------------------------------------------------ (d)
    print("(d) Str não precisa de aresta para Li")
    print("    Comparando P(Li=t | V, Str) para cada valor de Str:")
    for v in BOOL:
        vals = [prob({"Li": T}, {"V": v, "Str": s}) for s in RUA]
        base = prob({"Li": T}, {"V": v})
        linha = "  ".join(f"{s}={p:.6f}" for s, p in zip(RUA, vals))
        print(f"    V={fmt(v)}: {linha}  |  P(Li=t|V={fmt(v)}) = {base:.6f}")
    print("    -> conhecido V, Str não altera Li: Li ⟂ Str | V.")
    print("    Sem condicionar em V, Str influencia Li (indiretamente):")
    for s in RUA:
        print(f"      P(Li=t | Str={s}) = {prob({'Li': T}, {'Str': s}):.6f}")
    print()

    # Conferência das independências do enunciado
    print("Conferência das relações do enunciado:")
    for r, v in product(BOOL, BOOL):
        a = prob({"Li": T}, {"V": v, "R": r})
        b = prob({"Li": T}, {"V": v})
        print(f"    P(Li=t|V={fmt(v)},R={fmt(r)}) = {a:.6f}   P(Li=t|V={fmt(v)}) = {b:.6f}")
    for r, s in product(BOOL, RUA):
        a = prob({"V": T}, {"R": r, "Str": s})
        print(f"    P(V=t|R={fmt(r)},Str={s}) = {a:.6f}   P(V=t|R={fmt(r)}) = {P_V[r]:.6f}")
    print()

    # ------------------------------------------------------------------ (e)
    print("(e) P(V | Str = snow_covered)")
    p_r = sum(bern(P_Flw, flw) * P_R[("snow_covered", flw)] for flw in BOOL)
    print(f"    P(R=t | snow) = Σ_Flw P(R=t|snow,Flw)·P(Flw) = {p_r:.4f}")
    p_v = P_V[T] * p_r + P_V[F] * (1 - p_r)
    print(f"    P(V=t | snow) = P(V=t|R=t)·P(R=t|snow) + P(V=t|R=f)·P(R=f|snow)"
          f" = {p_v:.5f}")
    enum = prob({"V": T}, {"Str": "snow_covered"})
    print(f"    Por enumeração da conjunta: P(V=t | snow) = {enum:.5f}")
    print(f"    P(V | Str=snow_covered) = <{enum:.5f}, {1 - enum:.5f}>")


if __name__ == "__main__":
    main()
