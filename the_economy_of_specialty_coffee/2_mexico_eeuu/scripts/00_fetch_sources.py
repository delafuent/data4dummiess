"""Phase 0: fetch the discovery sources (directories / marketplaces) politely and save them under raw/_sources/.
They are used only to DISCOVER roasters; prices are always collected from the roaster's own shop."""
import json, re
from common import get, RAW

SRC = RAW / "_sources"
SRC.mkdir(exist_ok=True)
SOURCES = {
    "lotandorigin_coffee": "https://lotandorigin.com/coffee",
    "lotandorigin_roasters": "https://lotandorigin.com/roasters",
    "lotandorigin_api_roasters": "https://lotandorigin.com/api/roasters",
    "artfood_mx": "https://coffee.artfood.tv/mx/",
    "almanegra": "https://almanegra.cafe/",
    "queromaiscafe_mx": "https://queromaiscafe.com.br/mx",
}
log = []
for k, u in SOURCES.items():
    r, e = get(u)
    st = r.status_code if r is not None else None
    if r is not None and r.status_code == 200:
        ext = "json" if r.text.lstrip().startswith(("{", "[")) else "html"
        (SRC / f"{k}.{ext}").write_text(r.text, encoding="utf-8")
    log.append({"source": k, "url": u, "status": st, "error": e, "bytes": len(r.text) if r is not None else 0})
    print(k, st, e, flush=True)
(SRC / "sources_log.json").write_text(json.dumps(log, indent=1), encoding="utf-8")
