"""Ajusta a legenda antes de publicar na @beba.wellness:
1. Tira a linha "Quer revender? ..." (revenda é do perfil de empresas, não desta conta).
2. Põe a chamada do cupom (content/cta.json): com "posicao": "topo", a 1ª linha abre a legenda e o resto vai antes das hashtags;
   sem isso, tudo vai antes das hashtags. Troca qualquer versão antiga dela.
Uso: from cta import aplicar_cta ; legenda = aplicar_cta(legenda)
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

def aplicar_cta(legenda, cfg=None):
    cfg = cfg if cfg is not None else carregar()
    legenda = tirar_revenda(legenda)
    if not cfg.get("ativo") or not cfg.get("linhas"):
        return legenda
    cupom = cfg.get("cupom", "")
    linhas = [l for l in legenda.split("\n")
              if not (cupom and cupom in l) and l.strip() != "👉 Segue a @beba.wellness"]
    legenda = re.sub(r"\n{3,}", "\n\n", "\n".join(linhas)).strip()
    linhas_cta = list(cfg["linhas"])
    topo = ""
    if cfg.get("posicao") == "topo":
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
