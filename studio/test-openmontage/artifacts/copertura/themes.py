#!/usr/bin/env python3
"""5 temi campione: ID reali scaricabili per fonte. Solo metadati + 1 Range per fonte."""
import json, subprocess, sys, time, urllib.parse, urllib.request

UA = "HistResearch/0.1 (coverage probe)"
MET = "https://collectionapi.metmuseum.org/public/collection"


def js(url, t=45):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=t) as r:
            return json.loads(r.read())
    except Exception as e:
        return {"_err": str(e)[:120]}


def met(q, n=3, dep=None):
    p = {"hasImages": "true", "isPublicDomain": "true", "q": q}
    if dep:
        p["departmentId"] = dep
    x = js(f"{MET}/v1.1/search?" + urllib.parse.urlencode(p))
    out = {"total": x.get("total"), "items": []}
    for oid in (x.get("objectIDs") or [])[:n]:
        o = js(f"{MET}/v1/objects/{oid}")
        out["items"].append({"id": oid, "title": o.get("title"), "date": o.get("objectDate"), "cc0": o.get("isPublicDomain"), "img": o.get("primaryImage")})
    return out


def wellcome(q, n=3):
    x = js("https://api.wellcomecollection.org/catalogue/v2/images?" + urllib.parse.urlencode({"query": q, "pageSize": n, "locations.license": "pdm,cc-0,cc-by"}))
    return {"total": x.get("totalResults"), "items": [{"id": i["id"], "title": (i.get("source") or {}).get("title"), "license": i["locations"][0].get("license", {}).get("id"), "iiif": i["locations"][0]["url"]} for i in x.get("results", [])]}


def ia(q, n=3):
    x = js("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode({"q": q, "fl[]": ["identifier", "title", "year", "licenseurl"], "rows": n, "output": "json", "sort[]": "downloads desc"}, doseq=True))
    r = x.get("response", {})
    return {"total": r.get("numFound"), "items": r.get("docs", []), "note": "file su dnXXX.archive.org: bloccato dal proxy"}


def loc(path, q, dates=None, n=3, probe=False):
    p = {"fo": "json", "c": n, "q": q}
    if dates:
        p["dates"] = dates
    x = js(f"https://www.loc.gov/{path}/?" + urllib.parse.urlencode(p), t=60)
    out = {"total": x.get("pagination", {}).get("of"), "items": []}
    for it in x.get("results", [])[:n]:
        e = {"id": it.get("id"), "title": it.get("title"), "date": it.get("date")}
        if probe:
            d = js(it["id"].replace("http://", "https://") + "?fo=json", t=60)
            vids = [f.get("url") for r in d.get("resources", []) for g in r.get("files", []) for f in g if str(f.get("mimetype", "")).startswith("video/")]
            e["rights"] = (d.get("item") or {}).get("rights_advisory")
            if vids:
                e["mp4"] = vids[0]
                try:
                    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vids[0]], capture_output=True, text=True, timeout=40).stdout.strip()
                    e["duration_s"] = dur
                except Exception as ex:
                    e["duration_s"] = f"err {ex}"
        out["items"].append(e)
    return out


def rumsey(q, n=2):
    x = js("https://www.davidrumsey.com/luna/servlet/as/search?" + urllib.parse.urlencode({"q": q, "bs": n}))
    return {"total": x.get("totalResults"), "items": [{"title": r.get("displayName", "")[:120], "img_size2": r.get("urlSize2")} for r in x.get("results", [])[:n]], "license": "CC BY-NC-SA 3.0 (credit David Rumsey Map Collection) [Likely]"}


T = {
    "ice_age_dave": {"met": met("Paleolithic"), "met_mammoth": met("mammoth"), "wellcome": wellcome("mammoth"), "ia": ia("mediatype:movies AND (\"ice age\" OR mammoth OR neanderthal) AND licenseurl:*publicdomain*"), "loc_photos": loc("photos", "mammoth skeleton")},
    "egypt_superpower": {"met": met("pharaoh", dep=10), "met_ramesses": met("Ramesses"), "wellcome": wellcome("ancient Egypt"), "loc_photos": loc("photos", "pyramids Giza"), "loc_film": loc("film-and-videos", "egypt", dates="1890/1930", probe=True), "rumsey": rumsey("Egypt ancient"), "ia": ia("mediatype:movies AND egypt AND licenseurl:*publicdomain*")},
    "black_death": {"met": met("plague"), "met_danse": met("dance of death"), "wellcome": wellcome("plague"), "rumsey": rumsey("Europe 1350")},
    "napoleon_grand_army": {"met": met("Napoleon"), "met_retreat": met("retreat from Moscow"), "wellcome": wellcome("Napoleon"), "loc_prints": loc("pictures", "Napoleon Russia 1812"), "rumsey": rumsey("Russia 1812")},
    "battle_of_atlantic": {"loc_film": loc("film-and-videos", "convoy", dates="1939/1945", probe=True), "ia": ia("mediatype:movies AND (convoy OR u-boat) AND year:[1939 TO 1946]"), "loc_photos": loc("photos", "convoy Atlantic 1942"), "met": met("convoy")},
}
json.dump(T, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
print("ok")
