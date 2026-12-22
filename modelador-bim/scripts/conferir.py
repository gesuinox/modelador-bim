"""Confere uma receita de família e desenha a prévia em 3D.

    python conferir.py caminho/receita.json

Valida o formato (schema + regras por tipo de sólido), mostra um resumo e
grava previa-iso.png e previa-frente.png na pasta da receita. Os vazios
aparecem em vermelho translúcido, só para conferência. Conector escondido atrás
do modelo aparece com a seta tracejada (o recorte de verdade
acontece no Revit).
"""
import json
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
SCHEMA = os.path.join(AQUI, "..", "referencia", "receita.schema.json")

OBRIGATORIOS = {
    "caixa": ["centro", "tamanho"],
    "cilindro": ["base", "direcao", "raio", "altura"],
    "revolucao": ["eixo", "perfil"],
    "extrusao": ["plano", "perfil", "de", "ate"],
    "varredura": ["caminho", "raio"],
    "mescla": ["plano", "perfilBase", "perfilTopo", "de", "ate"],
}


# ------------------------------------------------------------- validação

def validar(receita):
    erros = []
    try:
        import jsonschema
        schema = json.load(open(SCHEMA, encoding="utf-8"))
        for e in sorted(jsonschema.Draft202012Validator(schema).iter_errors(receita), key=lambda e: list(e.path)):
            erros.append(f"{'/'.join(map(str, e.path)) or 'raiz'}: {e.message}")
    except ImportError:
        erros.append("(instale jsonschema para validar o formato completo: pip install jsonschema)")

    materiais = {m.get("nome") for m in receita.get("materiais", [])}
    vistos = set()
    for i, s in enumerate(receita.get("solidos", [])):
        nome = f"solidos/{i} ({s.get('id', '?')})"
        if s.get("id") in vistos:
            erros.append(f"{nome}: id repetido")
        vistos.add(s.get("id"))
        for campo in OBRIGATORIOS.get(s.get("tipo"), []):
            if campo not in s:
                erros.append(f"{nome}: falta '{campo}' para o tipo {s.get('tipo')}")
        if not s.get("vazio") and s.get("material") not in materiais:
            erros.append(f"{nome}: material '{s.get('material')}' não está em materiais")
        if s.get("tipo") == "mescla" and "perfilBase" in s and "perfilTopo" in s and len(s["perfilBase"]) != len(s["perfilTopo"]):
            erros.append(f"{nome}: perfilBase e perfilTopo precisam ter o mesmo número de pontos")
        if s.get("tipo") in ("extrusao", "mescla") and "de" in s and "ate" in s and s["de"] == s["ate"]:
            erros.append(f"{nome}: 'de' e 'ate' iguais (espessura zero)")
        if s.get("tipo") == "extrusao" and len(s.get("perfil", [])) < 3:
            erros.append(f"{nome}: perfil da extrusão precisa de pelo menos 3 pontos")
        if s.get("tipo") == "revolucao" and any(p[0] < 0 for p in s.get("perfil", [])):
            erros.append(f"{nome}: raio negativo no perfil da revolução")
    nomes_param = [p.get("nome") for p in receita.get("parametros", [])]
    tubos = [c for c in receita.get("conectores", []) if c.get("tipo") == "tubo"]
    for i, c in enumerate(receita.get("conectores", [])):
        nome = f"conectores/{i}"
        if c.get("tipo") == "tubo":
            for campo in ("fluxo", "diametro", "parametroDiametro"):
                if campo not in c:
                    erros.append(f"{nome}: conector de tubo sem '{campo}'")
            if c.get("parametroDiametro") and c["parametroDiametro"] not in nomes_param:
                erros.append(f"{nome}: parâmetro '{c['parametroDiametro']}' não existe em parametros")
        if c.get("tipo") == "eletrico" and c.get("sistema") not in ("potencia", "iluminacao", "dados"):
            erros.append(f"{nome}: sistema '{c.get('sistema')}' não é elétrico")
    cat = receita.get("categoria")
    if cat == "conexao_tubo":
        if "tipoPeca" not in receita:
            erros.append("conexão de tubo sem 'tipoPeca'")
        if len(tubos) < (1 if receita.get("tipoPeca") == "tampao" else 2):
            erros.append("conexão de tubo precisa de conectores de tubo nas bocas")
        if any(c.get("fluxo") != "bidirecional" for c in tubos):
            erros.append("conexão de tubo: os conectores devem ser bidirecionais")
    if cat in ("equipamento_mecanico", "louca") and tubos:
        fluxos = {c.get("fluxo") for c in tubos}
        if "entrada" not in fluxos or not ({"saida"} & fluxos or any(c.get("sistema") == "esgoto" for c in tubos)):
            erros.append("equipamento com água precisa de conector de entrada e de saída (ou esgoto)")
    for obrig in ("Largura", "Profundidade", "Altura"):
        if obrig not in nomes_param:
            erros.append(f"parametros: falta '{obrig}'")
    return erros


# --------------------------------------------------------- malhas (faces)

def _base_ortonormal(d):
    d = np.asarray(d, float)
    d = d / np.linalg.norm(d)
    a = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(d, a); u /= np.linalg.norm(u)
    v = np.cross(d, u)
    return d, u, v


def _para_3d(plano, u, v, w):
    """(u, v) no plano e w ao longo da normal -> (x, y, z)."""
    if plano == "XY":
        return (u, v, w)
    if plano == "XZ":
        return (u, w, v)
    return (w, u, v)  # YZ


def _prisma(anel_baixo, anel_cima):
    faces = [anel_baixo[::-1], anel_cima]
    n = len(anel_baixo)
    for i in range(n):
        j = (i + 1) % n
        faces.append([anel_baixo[i], anel_baixo[j], anel_cima[j], anel_cima[i]])
    return faces


def faces_do_solido(s):
    t = s["tipo"]
    if t == "caixa":
        cx, cy, cz = s["centro"]; dx, dy, dz = s["tamanho"]
        ang = math.radians(s.get("rotacaoZ", 0))
        c, sn = math.cos(ang), math.sin(ang)
        cantos = [(-dx / 2, -dy / 2), (dx / 2, -dy / 2), (dx / 2, dy / 2), (-dx / 2, dy / 2)]
        gir = [(cx + x * c - y * sn, cy + x * sn + y * c) for x, y in cantos]
        return _prisma([(x, y, cz - dz / 2) for x, y in gir], [(x, y, cz + dz / 2) for x, y in gir])
    if t == "cilindro":
        d, u, v = _base_ortonormal(s["direcao"])
        b = np.asarray(s["base"], float); r = s["raio"]; h = s["altura"]
        n = 32
        anel = [b + r * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * v) for k in range(n)]
        return _prisma([tuple(p) for p in anel], [tuple(p + h * d) for p in anel])
    if t == "revolucao":
        d, u, v = _base_ortonormal(s["eixo"]["direcao"])
        o = np.asarray(s["eixo"]["origem"], float)
        perfil = s["perfil"]; ang = math.radians(s.get("angulo", 360)); n = 36
        passos = n if ang >= 2 * math.pi - 1e-6 else n + 1
        def ponto(r, z, k):
            a = ang * k / n
            return tuple(o + z * d + r * (math.cos(a) * u + math.sin(a) * v))
        faces = []
        for k in range(n):
            k2 = (k + 1) % passos if passos == n else k + 1
            for i in range(len(perfil) - 1):
                (r1, z1), (r2, z2) = perfil[i], perfil[i + 1]
                faces.append([ponto(r1, z1, k), ponto(r2, z2, k), ponto(r2, z2, k2), ponto(r1, z1, k2)])
        return faces
    if t == "extrusao":
        p = s["plano"]; de, ate = s["de"], s["ate"]
        baixo = [_para_3d(p, a, b, de) for a, b in s["perfil"]]
        cima = [_para_3d(p, a, b, ate) for a, b in s["perfil"]]
        return _prisma(baixo, cima)
    if t == "mescla":
        p = s["plano"]
        baixo = [_para_3d(p, a, b, s["de"]) for a, b in s["perfilBase"]]
        cima = [_para_3d(p, a, b, s["ate"]) for a, b in s["perfilTopo"]]
        return _prisma(baixo, cima)
    if t == "varredura":
        cam = [np.asarray(q, float) for q in s["caminho"]]; r = s["raio"]; n = 16
        faces = []
        for a, b in zip(cam, cam[1:]):
            d, u, v = _base_ortonormal(b - a)
            anel_a = [tuple(a + r * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * v)) for k in range(n)]
            anel_b = [tuple(b + r * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * v)) for k in range(n)]
            faces += _prisma(anel_a, anel_b)
        return faces
    return []


# ---------------------------------------------------------------- prévia

def desenhar(receita, destino_base, tamanho=900):
    """Renderiza com z-buffer (cada pixel guarda a face mais próxima): peças finas
    encostadas, como a tela na frente do painel, aparecem na ordem certa."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cores = {m["nome"]: m["cor"] for m in receita["materiais"]}
    def rgb(hexa):
        h = hexa.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

    # triângulos de todas as peças: (3 vértices, índice da peça)
    tris, dono = [], []
    for k, s in enumerate(receita["solidos"]):
        for f in faces_do_solido(s):
            f = np.asarray(f, float)
            for i in range(1, len(f) - 1):
                tris.append([f[0], f[i], f[i + 1]]); dono.append(k)
    tris = np.asarray(tris); dono = np.asarray(dono)
    pts = tris.reshape(-1, 3)
    mn, mx = pts.min(0), pts.max(0)
    lado = (mx - mn).max()
    vazio = np.array([bool(s.get("vazio")) for s in receita["solidos"]])
    cor_peca = np.array([rgb("#E04040") if s.get("vazio") else rgb(cores.get(s.get("material"), "#999999")) for s in receita["solidos"]])

    vistas = {"iso": (24, -55), "frente": (4, -90), "tras": (18, 120)}
    for nome, (elev, azim) in vistas.items():
        e, a = np.radians(elev), np.radians(azim)
        v = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])     # para o observador
        r = np.cross([0, 0, 1.0], v); r /= np.linalg.norm(r)
        u = np.cross(v, r)
        proj = lambda P: np.stack([P @ r, P @ u, P @ v], -1)
        T = proj(tris)
        xy = T[..., :2].reshape(-1, 2)
        # as pontas das setas dos conectores (com folga para o rótulo) entram no enquadramento
        pontas = [np.asarray(c["posicao"], float) + np.asarray(c["direcao"], float) / np.linalg.norm(c["direcao"]) * lado * 0.32
                  for c in receita.get("conectores", [])]
        if pontas:
            xy = np.vstack([xy, proj(np.asarray(pontas))[:, :2]])
        lo, hi = xy.min(0), xy.max(0)
        esc = (tamanho * 0.84) / max(hi - lo)
        cen = (lo + hi) / 2
        Px = (T[..., 0] - cen[0]) * esc + tamanho / 2
        Py = tamanho / 2 - (T[..., 1] - cen[1]) * esc
        Pz = T[..., 2]

        prof = np.full((tamanho, tamanho), -np.inf); img = np.ones((tamanho, tamanho, 3)); quem = np.full((tamanho, tamanho), -1)
        prof_v = np.full((tamanho, tamanho), -np.inf)
        luz = 0.45 * v + 0.55 * np.array([-0.35, -0.55, 0.75]); luz /= np.linalg.norm(luz)
        for t in range(len(tris)):
            x0, x1, x2 = Px[t]; y0, y1, y2 = Py[t]; z0, z1, z2 = Pz[t]
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(area) < 1e-9:
                continue
            bx0, bx1 = int(max(0, np.floor(min(x0, x1, x2)))), int(min(tamanho - 1, np.ceil(max(x0, x1, x2))))
            by0, by1 = int(max(0, np.floor(min(y0, y1, y2)))), int(min(tamanho - 1, np.ceil(max(y0, y1, y2))))
            if bx1 < bx0 or by1 < by0:
                continue
            gx, gy = np.meshgrid(np.arange(bx0, bx1 + 1) + 0.5, np.arange(by0, by1 + 1) + 0.5)
            w0 = ((x1 - gx) * (y2 - gy) - (x2 - gx) * (y1 - gy)) / area
            w1 = ((x2 - gx) * (y0 - gy) - (x0 - gx) * (y2 - gy)) / area
            w2 = 1 - w0 - w1
            dentro = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not dentro.any():
                continue
            z = w0 * z0 + w1 * z1 + w2 * z2
            k = dono[t]
            n = np.cross(tris[t][1] - tris[t][0], tris[t][2] - tris[t][0]); nn = np.linalg.norm(n)
            luzk = 0.5 + 0.5 * abs(float(n @ luz) / nn) if nn > 1e-12 else 0.8
            alvo = (prof_v if vazio[k] else prof)[by0:by1 + 1, bx0:bx1 + 1]
            novo = dentro & (z > alvo)
            alvo[novo] = z[novo]
            if not vazio[k]:
                img[by0:by1 + 1, bx0:bx1 + 1][novo] = cor_peca[k] * luzk
                quem[by0:by1 + 1, bx0:bx1 + 1][novo] = k

        # contorno: troca de peça ou salto de profundidade entre pixels vizinhos
        borda = np.zeros_like(quem, bool)
        salto = lado * 0.01
        for dy, dx in ((0, 1), (1, 0)):
            q1, q2 = quem[: tamanho - dy, : tamanho - dx], quem[dy:, dx:]
            p1, p2 = prof[: tamanho - dy, : tamanho - dx], prof[dy:, dx:]
            with np.errstate(invalid="ignore"):
                b = (q1 != q2) | (np.abs(np.nan_to_num(p1 - p2, posinf=1e9, neginf=1e9)) > salto)
            borda[: tamanho - dy, : tamanho - dx] |= b
        img[borda & (quem >= 0)] *= 0.55
        img[borda & (quem < 0)] = np.minimum(img[borda & (quem < 0)], 0.35)
        # vazios: vermelho translúcido por cima, para conferir onde recortam
        mv = np.isfinite(prof_v)
        img[mv] = img[mv] * 0.65 + rgb("#E04040") * 0.35

        fig = plt.figure(figsize=(7, 7), dpi=130)
        ax = fig.add_axes([0, 0, 1, 0.94]); ax.imshow(img.clip(0, 1)); ax.set_axis_off()
        ax.set_xlim(0, tamanho); ax.set_ylim(tamanho, 0)
        rotulos = {"entrada": ("#1f6feb", "entrada"), "saida": ("#2da44e", "saída"), "bidirecional": ("#8250df", "")}
        for c in receita.get("conectores", []):
            if c["tipo"] == "eletrico":
                cor, txt = "#e8890c", {"dados": "dados", "iluminacao": "iluminação"}.get(c.get("sistema"), "elétrico")
            else:
                cor, txt = rotulos.get(c.get("fluxo"), ("#8250df", ""))
                txt = f"{txt} Ø{c.get('diametro', 0):g}".strip()
            p0 = np.asarray(c["posicao"], float); d = np.asarray(c["direcao"], float); d /= np.linalg.norm(d)
            def tela(P):
                q = proj(P); return ((q[0] - cen[0]) * esc + tamanho / 2, tamanho / 2 - (q[1] - cen[1]) * esc)
            a0, a1 = tela(p0), tela(p0 + d * lado * 0.22)
            if np.hypot(a1[0] - a0[0], a1[1] - a0[1]) < 25:   # conector apontando para a câmera ou para longe
                a1 = (a0[0] + 45, a0[1] - 45)
            escondido = p0 @ v < prof_no_ponto(prof, a0) - lado * 0.02
            ax.annotate(txt, xy=a0, xytext=a1, color=cor, fontsize=8, fontweight="bold", ha="center", va="center",
                        alpha=0.55 if escondido else 1,
                        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=cor, lw=0.9),
                        arrowprops=dict(arrowstyle="<-", color=cor, lw=2, shrinkA=0, shrinkB=2, linestyle="--" if escondido else "-"))
        fig.suptitle(f"{receita['nome']}  ·  {mx[0]-mn[0]:.0f} × {mx[1]-mn[1]:.0f} × {mx[2]-mn[2]:.0f} mm  ·  {nome}", fontsize=9, y=0.985)
        caminho = f"{destino_base}-{nome}.png"
        fig.savefig(caminho, facecolor="white"); plt.close(fig)
        print("prévia:", caminho)
    return mn, mx


def prof_no_ponto(prof, xy):
    x, y = int(round(xy[0])), int(round(xy[1]))
    if 0 <= y < prof.shape[0] and 0 <= x < prof.shape[1] and np.isfinite(prof[y, x]):
        return prof[y, x]
    return -np.inf


def main():
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    caminho = sys.argv[1]
    receita = json.load(open(caminho, encoding="utf-8"))
    erros = validar(receita)
    print(f"{receita.get('nome')} · {receita.get('categoria')} · {len(receita.get('solidos', []))} sólidos · {len(receita.get('conectores', []))} conectores")
    if erros:
        print("\nPROBLEMAS:"); [print(" -", e) for e in erros]
        if any(not e.startswith("(") for e in erros):
            sys.exit(1)
    mn, mx = desenhar(receita, os.path.join(os.path.dirname(os.path.abspath(caminho)), "previa"))
    params = {p["nome"]: p["valor"] for p in receita["parametros"]}
    medidas = mx - mn
    for nome, eixo in (("Largura", 0), ("Profundidade", 1), ("Altura", 2)):
        if isinstance(params.get(nome), (int, float)) and abs(params[nome] - medidas[eixo]) > max(5, 0.03 * params[nome]):
            print(f"aviso: {nome} = {params[nome]} mm, mas a geometria mede {medidas[eixo]:.0f} mm")
    print("ok")


if __name__ == "__main__":
    main()
