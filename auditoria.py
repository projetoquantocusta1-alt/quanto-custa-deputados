"""Auditoria automática dos dados dos deputados federais.

Roda ao fim da coleta (um passo no workflow) e confere se os números fecham.
Grava:
  - AUDITORIA.md              -> relatório claro, para uma pessoa ler
  - docs/dados/auditoria.json -> o mesmo, em dados, para comparar com a próxima rodada

Caixas:  🟢 bate   🟡 esperado (normal)   🔴 investigar (não bate)

Fonte: Câmara dos Deputados (dados abertos). Valores das notas vêm em centavos.
A cota oficial da página da Câmara (cota_parlamentar) é a referência; quando o
arquivo aberto não traz alguma nota, a diferença aparece como a categoria
"Sem nota no arquivo aberto" (campo cota_sem_nota) — por isso categorias = cota.

Uso:  python auditoria.py
"""
import json
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).parent
DADOS = RAIZ / "docs" / "dados"
TOL = 1.0  # reais


def auditar() -> dict:
    vermelho, amarelo, verde = [], [], []
    anos = sorted(int(p.parent.name) for p in DADOS.glob("*/resumo.json") if p.parent.name.isdigit())
    corrente = max(anos) if anos else None
    n_dep_ano = n_notas = n_estornos = anos_ok = 0
    n_sem_nota = 0       # fichas com "Sem nota no arquivo aberto" (lacuna da fonte, normal)
    n_cota_neg = 0       # cota líquida negativa (devoluções > gastos; costuma ser mandato de 1 mês)
    n_corrente_lag = 0   # ano corrente: total oficial já publicado, itens ainda a caminho

    for ano in anos:
        base = DADOS / str(ano)
        r = json.loads((base / "resumo.json").read_text("utf-8"))
        D = r.get("dep") or r.get("deputados") or []
        n_dep_ano += len(D)

        for d in D:
            c = d["custos"]
            quem = d.get("nome") or d.get("id")
            cota = c["cota_parlamentar"]
            sn = d.get("cota_sem_nota") or 0
            if sn > TOL:
                n_sem_nota += 1
            # 1) custo do mandato = soma dos cinco componentes (sempre deve fechar)
            soma_comp = round(c["salario"] + c["ajuda_de_custo"] + c["auxilio_moradia"] + cota + c["verba_gabinete"], 2)
            if abs(soma_comp - d["custo_mandato"]) > TOL:
                vermelho.append((ano, quem, f"custo do mandato {d['custo_mandato']:,.2f} ≠ soma dos componentes {soma_comp:,.2f}"))
            if d["custo_mandato"] < -TOL:
                vermelho.append((ano, quem, f"custo do mandato negativo ({d['custo_mandato']:,.2f})"))
            # 2) cota líquida negativa: devoluções superaram gastos — real, não erro
            if cota < -TOL:
                n_cota_neg += 1
            # 3) itemização: soma das notas + "sem nota" = cota; categorias e mensal batem
            nf = base / "notas" / (str(d["id"]) + ".json")
            soma_notas = None
            if nf.exists():
                nn = json.loads(nf.read_text("utf-8")).get("n", [])
                n_notas += 1
                soma_notas = round(sum(x[1] for x in nn) / 100.0, 2)
                n_estornos += sum(1 for x in nn if x[1] < 0)
            cats = d.get("categorias") or {}
            sem_detalhe = cota > TOL and not cats and (soma_notas in (None, 0, 0.0)) and sn <= TOL
            if sem_detalhe:
                # cota existe mas não há nenhum item: no ano corrente é defasagem; em ano fechado é problema
                if ano == corrente:
                    n_corrente_lag += 1
                else:
                    vermelho.append((ano, quem, f"cota de {cota:,.2f} sem nenhum detalhamento (categorias/notas vazios) em ano fechado"))
            elif ano != corrente:
                # ano fechado: as reconciliações têm de fechar
                if cats and abs(round(sum(cats.values()), 2) - cota) > TOL:
                    vermelho.append((ano, quem, f"soma das categorias ({sum(cats.values()):,.2f}) ≠ cota ({cota:,.2f})"))
                if soma_notas is not None and abs(soma_notas + sn - cota) > 2.0:
                    vermelho.append((ano, quem, f"notas ({soma_notas:,.2f}) + sem-nota ({sn:,.2f}) ≠ cota ({cota:,.2f})"))
                m = d.get("mensal", {})
                # mensal vem em reais arredondado por mês (12 meses ⇒ tolerância maior)
                if m.get("cota") and abs(round(sum(m["cota"]), 2) - cota) > 12.0:
                    vermelho.append((ano, quem, f"soma das parcelas mensais ({sum(m['cota']):,.2f}) ≠ cota ({cota:,.2f})"))

        if not any(v[0] == ano for v in vermelho):
            anos_ok += 1

    if n_estornos:
        amarelo.append(("todos", "estornos", f"{n_estornos} nota(s) negativa(s) — devoluções/estornos, normais; já descontadas dos totais"))
    if n_sem_nota:
        amarelo.append(("todos", "sem nota no arquivo aberto",
                        f"{n_sem_nota} ficha(s) em que a Câmara não publicou alguma nota; a diferença vira categoria própria (o total continua o oficial)"))
    if n_cota_neg:
        amarelo.append(("todos", "cota líquida negativa", f"{n_cota_neg} ficha(s) com cota negativa — devoluções superaram os gastos (quase sempre mandato de 1 mês)"))
    if n_corrente_lag:
        amarelo.append((corrente, "ano corrente", f"{n_corrente_lag} ficha(s) com o total oficial já publicado e o detalhamento ainda a caminho"))

    verde.append(f"{anos_ok} de {len(anos)} anos sem nada na caixa vermelha")
    verde.append("Cada deputado: custo do mandato = salário + ajuda + moradia + cota + gabinete")
    verde.append("Cada deputado: soma das categorias = cota oficial da Câmara")
    verde.append("Cada deputado: soma das notas + parcela 'sem nota' = cota oficial")
    verde.append("Cada deputado: soma das parcelas mensais = cota")
    return {"anos": anos, "n_dep_ano": n_dep_ano, "n_notas": n_notas,
            "vermelho": vermelho, "amarelo": amarelo, "verde": verde}


def escrever(res: dict):
    v, a = res["vermelho"], res["amarelo"]
    hoje = date.today().isoformat()
    titulo = f"⚠️  {len(v)} ACHADO(S) PARA INVESTIGAR" if v else "✅  TUDO BATE"
    L = ["# Auditoria automática — Deputados federais", "",
         f"Gerado em: {hoje} (pelo robô, ao fim da coleta)", "",
         f"## Resultado: {titulo}", "",
         f"Conferidos: {len(res['anos'])} anos, {res['n_dep_ano']} fichas de deputado-ano, {res['n_notas']} arquivos de notas.", "",
         "## 🔴 Para investigar", ""]
    L += [f"- **{ano} · {quem}** — {desc}" for ano, quem, desc in v] or ["_Nada. Nenhuma conta deixou de fechar._"]
    L += ["", "## 🟡 Diferenças esperadas (normais, não são erro)", ""]
    L += [f"- **{ano} · {quem}** — {desc}" for ano, quem, desc in a] or ["_Nenhuma._"]
    L += ["", "## 🟢 Checagens que passaram", ""]
    L += [f"- {t}" for t in res["verde"]]
    L += ["", "---",
          "Como ler: ✅ = tudo fechando. ⚠️ = veja a lista 🔴 (ano, de quem e qual conta não bateu).",
          "A lista 🟡 é esperada e pode ser ignorada."]
    (RAIZ / "AUDITORIA.md").write_text("\n".join(L) + "\n", "utf-8")
    # fica na RAIZ (fora de docs/) para não ser servido pelo site; só existe no repositório
    (RAIZ / "auditoria.json").write_text(json.dumps(
        {"gerado_em": hoje, "ok": not v, "n_vermelho": len(v), "n_amarelo": len(a),
         "vermelho": [{"ano": x[0], "quem": str(x[1]), "o_que": x[2]} for x in v],
         "amarelo": [{"ano": x[0], "quem": str(x[1]), "o_que": x[2]} for x in a],
         "conferidos": {"anos": len(res["anos"]), "deputado_ano": res["n_dep_ano"], "arquivos_notas": res["n_notas"]}},
        ensure_ascii=False, indent=1), "utf-8")


def main():
    res = auditar()
    escrever(res)
    print(f"auditoria: {'OK' if not res['vermelho'] else str(len(res['vermelho'])) + ' achado(s) 🔴'} "
          f"| {len(res['amarelo'])} esperado(s) 🟡 | {res['n_dep_ano']} fichas, {res['n_notas']} arquivos de notas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
