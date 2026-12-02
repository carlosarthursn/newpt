# Uso: python3 livro/apostilas.py
# Gera uma apostila por nível (só lições de inglês e alemão, sem notícias) para ver o tamanho de cada um.
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import livro as L
d = json.loads(L.DATA.read_text(encoding="utf-8"))
NOMES = {"a1": "iniciante", "b1": "intermediario", "c1": "avancado"}
L.BUILD.mkdir(parents=True, exist_ok=True)
for niv, nome in NOMES.items():
    licoes = []
    for t in L.TRILHAS:
        if t.split("-")[1] != niv:
            continue
        k = 1
        while (L.CURSO / f"{t}-{k:02d}.html").exists():
            licoes.append((t, k, (L.CURSO / f"{t}-{k:02d}.html").read_text(encoding="utf-8")))
            k += 1
    rot = f"Apostila · {L.NIVEL[niv]}"
    def html(pg=None, extra=False):
        h = L.montar_html(d, 0, 1, "2026-12-02", [], licoes, [], pg, extra, ativas=[], anteriores={})
        h = h.replace("Fascículo 00", rot).replace("Sem notícias novas neste fascículo", f"Inglês e alemão · {L.NIVEL[niv]}")
        h = re.sub(r'<div class="tiles">.*?</div>(?=\s*<div class="info">)', "", h, flags=re.S)
        h = h.replace('<span class="n">00</span>', f'<span class="n">{niv.upper()}</span>')
        return h
    hp = L.BUILD / f"apostila-{nome}.html"
    hp.write_text(html(), encoding="utf-8")
    r1 = L.render(hp, L.BUILD / "passo1.pdf")
    pag = {m: i for m, i in r1["marks"].items()}
    hp.write_text(html(pag, r1["pages"] % 2 == 1), encoding="utf-8")
    cor = L.LIVRO / f"apostila-{nome}.pdf"
    r2 = L.render(hp, cor)
    por = {}
    for t, k, _ in licoes:
        por.setdefault(t, []).append(k)
    print(f"{nome}: {r2['pages']} páginas | " + ", ".join(f"{t} {min(v)}-{max(v)}" for t, v in por.items()))
