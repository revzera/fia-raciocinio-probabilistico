# Raciocínio Probabilístico — Rede bayesiana do farol de bicicleta

Trabalho de Metodologias Ativas da disciplina **Inteligência Artificial** (UFAM / IComp).

**Professor:** Edjard Mota  
**Aluno:** Paulo Ricardo Lima de Souza  
**Turma:** CB01

O objetivo é montar uma rede bayesiana para diagnosticar um farol de bicicleta movido a dínamo.

| Variável | Significado | Valores |
|---|---|---|
| `Li`  | Luz ligada | t/f |
| `Str` | Condição da rua | dry, wet, snow_covered |
| `Flw` | Volante do dínamo desgastado | t/f |
| `R`   | Dínamo deslizando | t/f |
| `V`   | Dínamo mostra tensão | t/f |
| `B`   | Lâmpada ok | t/f |
| `K`   | Cabo ok | t/f |

## Rede

![Rede bayesiana](figuras/rede_bayesiana.png)

```
Str ─┐
     ├─► R ─► V ─┐
Flw ─┘           │
           B ────┼─► Li
           K ────┘
```

P(Str, Flw, R, V, B, K, Li) = P(Str) · P(Flw) · P(R | Str, Flw) · P(V | R) · P(B) · P(K) · P(Li | V, B, K)

## Respostas (1ª questão)

A resolução completa, com as explicações dos itens (a) a (e), está em [`respostas.pdf`](respostas.pdf).

| Item | Resumo |
|---|---|
| (a) | Arestas `Str→R`, `Flw→R`, `R→V`, `V→Li`, `B→Li`, `K→Li` |
| (b) | Além da tabela P(Li \| V, B, K), dada no enunciado, a rede precisa de P(Str), P(Flw), P(B), P(K), P(R \| Str, Flw) e P(V \| R), que foram criadas no item (c) |
| (c) | Os valores escolhidos estão em `rede_bayesiana.py` e na figura |
| (d) | P(Li \| V, Str) = P(Li \| V): a rua só afeta a luz passando pelo dínamo (Str→R→V→Li) |
| (e) | P(V \| Str = snow_covered) = ⟨0,34475; 0,65525⟩ |

## Arquivos

- `rede_bayesiana.py`: tabelas de probabilidade e cálculo por enumeração da distribuição conjunta,
  em Python puro. Também confere as relações do enunciado e os resultados dos itens (d) e (e).
- `desenhar_rede.py`: gera `figuras/rede_bayesiana.png`.

## Como executar

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

python rede_bayesiana.py   # resultados no terminal
python desenhar_rede.py    # figura
```

O `rede_bayesiana.py` roda sem instalar nada. O `desenhar_rede.py` precisa do matplotlib.
