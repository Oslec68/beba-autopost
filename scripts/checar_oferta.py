"""Decide se o disparo automático das 13h publica uma arte de oferta (cupom) no lugar do Reel.

Grava modo=oferta ou modo=reel em $GITHUB_OUTPUT. Dá "oferta" quando:
- content/ofertas.json está com "ativo": true;
- o disparo é o da hora do almoço (12h a 14h59 de Brasília);
- a última oferta publicada (ids "of..." em state/posted_feed.json) saiu há mais de "intervalo_horas", ou nunca saiu.
"""
import datetime, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(p, d):
    try:
        return json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
    except (OSError, ValueError):
        return d

def decidir(agora=None):
    cfg = load("content/ofertas.json", {})
    if not cfg.get("ativo") or not cfg.get("itens"):
        return "reel", "ofertas desligadas"
    agora = agora or datetime.datetime.now(datetime.timezone.utc)
    brt = agora.astimezone(datetime.timezone(datetime.timedelta(hours=-3)))
    if not 12 <= brt.hour < 15:
        return "reel", f"fora do horário das ofertas ({brt:%H:%M})"
    ofs = [x for x in load("state/posted_feed.json", []) if x.get("id", "").startswith("of") and x.get("quando")]
    if ofs:
        ultima = datetime.datetime.fromisoformat(ofs[-1]["quando"])
        horas = (agora - ultima).total_seconds() / 3600
        if horas < cfg.get("intervalo_horas", 68):
            return "reel", f"última oferta {ofs[-1]['id']} há {horas:.0f} h"
        return "oferta", f"última oferta {ofs[-1]['id']} há {horas:.0f} h"
    return "oferta", "nenhuma oferta publicada ainda"

if __name__ == "__main__":
    modo, motivo = decidir()
    print(f"modo={modo} ({motivo})")
    saida = os.environ.get("GITHUB_OUTPUT")
    if saida:
        with open(saida, "a") as f:
            f.write(f"modo={modo}\n")
