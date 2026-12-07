import sys, json
sys.path.insert(0, "/home/user/openmontageinc/openmontage")
from tools.video.direct_clip_search import DirectClipSearch
R = "/tmp/claude-0/s/384565725617/scratchpad/om/doc/raw"
qs = [{"query": "San Francisco earthquake 1906", "slot_id": "s_quake", "kind": "video"},
      {"query": "Market Street San Francisco 1906", "slot_id": "s_market", "kind": "video"},
      {"query": "San Francisco earthquake fire ruins 1906", "slot_id": "s_ruins", "kind": "image"},
      {"query": "San Francisco rebuilding 1907", "slot_id": "s_rebuild", "kind": "image"}]
out = {}
for src in ["loc", "archive_org", "wikimedia", "nasa", "nara", "openverse"]:
    res = DirectClipSearch().execute({"output_dir": f"{R}/{src}", "queries": qs[:2] if src != "loc" else qs, "sources": [src], "clips_per_query": 3,
                                      "filters": {"max_duration": 900}})
    d = res.data or {}
    out[src] = {"ok": res.success, "err": (res.error or "")[:200], "n": d.get("total_downloaded", d.get("downloaded")),
                "keys": list(d.keys())[:8]}
    print(src, json.dumps(out[src])[:400], flush=True)
json.dump(out, open(f"{R}/search_summary.json", "w"), indent=1)
