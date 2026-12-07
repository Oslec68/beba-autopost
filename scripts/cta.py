"""Ajusta a legenda antes de publicar na @beba.wellness:
1. Tira a linha "Quer revender? ..." (revenda é do perfil de empresas, não desta conta).
2. Põe a chamada do cupom (content/cta.json): com "posicao": "topo", a 1ª linha abre a legenda e o resto vai antes das hashtags;
   sem isso, tudo vai antes das hashtags. Troca qualquer versão antiga dela.
3. Regra do Celso (05/12/2026): post que fala do OXXO NÃO leva cupom. Se a legenda (ou o vídeo/arte, via oxxo=True)
   cita o OXXO, as linhas do cupom saem e fica só o "Segue" antes das hashtags. O cupom fica só nas artes de oferta
   da assinatura (content/ofertas.json), que não citam o OXXO. Com "cupom_so_em_ofertas": true em cta.json
   (divisão combinada com o Celso em 05/12/2026), nenhum Reel/carrossel leva cupom, só as artes de oferta.
Uso: from cta import aplicar_cta ; legenda = aplicar_cta(legenda, oxxo=post.get("oxxo"))
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ = os.path.join(ROOT, "content", "cta.json")

def carregar():
    try:
        return json.load(open(ARQ, encoding="utf-8"))
    except (OSError, ValueError):
        return {"ativo": False}

def tirar_revenda(legenda):
    linhas = [l for l in legenda.split("\n") if not l.strip().startswith("Quer revender")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(linhas)).strip()

def legenda_reels(cfg=None):
    """Legenda fixa dos Reels (content/cta.json, "legenda_reels"), texto exato do Celso (07/12/2026). None se não houver."""
    cfg = cfg if cfg is not None else carregar()
    leg = (cfg.get("legenda_reels") or "").strip()
    return leg or None

def cita_oxxo(texto):
    return "oxxo" in (texto or "").lower()

def aplicar_cta(legenda, cfg=None, oxxo=False):
    cfg = cfg if cfg is not None else carregar()
    legenda = tirar_revenda(legenda)
    if not cfg.get("ativo") or not cfg.get("linhas"):
        return legenda
    cupom = cfg.get("cupom", "")
    linhas = [l for l in legenda.split("\n")
              if not (cupom and cupom in l) and l.strip() != "👉 Segue a @beba.wellness"]
    legenda = re.sub(r"\n{3,}", "\n\n", "\n".join(linhas)).strip()
    linhas_cta = list(cfg["linhas"])
    sem_cupom = bool(oxxo) or cita_oxxo(legenda) or bool(cfg.get("cupom_so_em_ofertas"))
    if sem_cupom:
        # post do OXXO: nada de cupom (só o "Segue")
        linhas_cta = [l for l in linhas_cta if not (cupom and cupom in l) and "%" not in l]
    topo = ""
    if cfg.get("posicao") == "topo" and not sem_cupom:
        # 1ª linha do cupom abre a legenda (aparece sem clicar em "mais"); o resto fica antes das hashtags
        topo = linhas_cta.pop(0)
    bloco = "\n".join(linhas_cta)
    pars = legenda.split("\n\n")
    if bloco:
        if len(pars) > 1 and pars[-1].lstrip().startswith("#"):
            pars = pars[:-1] + [bloco, pars[-1]]
        else:
            pars = pars + [bloco]
    legenda = "\n\n".join(pars)
    return (topo + "\n" + legenda) if topo else legenda

if __name__ == "__main__":
    import sys
    print(aplicar_cta(sys.stdin.read()))
