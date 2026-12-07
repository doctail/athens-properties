#!/usr/bin/env python3
"""Misure di copertura footage/immagini gratuite. Solo stdlib, richieste piccole."""
import json, sys, time, urllib.parse, urllib.request

UA = "HistResearch/0.1 (coverage probe)"
OUT = sys.argv[1]
R = {"started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def get(url, rng=None, timeout=45):
    h = {"User-Agent": UA}
    if rng:
        h["Range"] = rng
    t = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
            b = r.read()
            return r.status, b, round(time.time() - t, 2), r.geturl(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300], round(time.time() - t, 2), url, {}
    except Exception as e:
        return 0, str(e).encode()[:300], round(time.time() - t, 2), url, {}


def js(url):
    s, b, t, u, h = get(url)
    try:
        return s, json.loads(b), t
    except Exception:
        return s, None, t


def save():
    json.dump(R, open(OUT, "w"), indent=1, ensure_ascii=False)


# ---------------- LOC
def loc_count(path, q=None, dates=None):
    p = {"fo": "json", "c": 1, "at": "pagination"}
    if q:
        p["q"] = q
    if dates:
        p["dates"] = dates
    s, d, t = js(f"https://www.loc.gov/{path}/?" + urllib.parse.urlencode(p))
    n = (d or {}).get("pagination", {}).get("of") if d else None
    return {"n": n, "status": s, "sec": t}


which = set(sys.argv[2:]) or {"loc", "met", "wellcome", "ia", "rumsey", "commons"}
if "loc" in which:
    L = R["loc"] = {"film_by_decade": {}, "film_by_city": {}, "photo_by_city": {}, "map_by_city": {}}
    for d0 in range(1890, 1970, 10):
        L["film_by_decade"][str(d0)] = loc_count("film-and-videos", dates=f"{d0}/{d0+9}")
    for c in ["New York", "San Francisco", "Chicago", "Washington", "Pittsburgh", "Boston", "Paris", "London", "Rome", "Athens"]:
        L["film_by_city"][c] = loc_count("film-and-videos", q=c, dates="1890/1930")
        L["photo_by_city"][c] = loc_count("photos", q=c)
        L["map_by_city"][c] = loc_count("maps", q=c, dates="1500/1900")
        save()
    # 1 file di prova: primo film 1900-1909 con mp4
    s, d, t = js("https://www.loc.gov/film-and-videos/?" + urllib.parse.urlencode({"fo": "json", "c": 5, "dates": "1900/1909", "q": "new york"}))
    test = {}
    for it in (d or {}).get("results", []):
        s2, d2, t2 = js(it["id"].replace("http://", "https://") + "?fo=json")
        res = (d2 or {}).get("resources", [{}])
        vids = [f.get("url") for r in res for grp in r.get("files", []) for f in grp if str(f.get("mimetype", "")).startswith("video/")]
        if vids:
            s3, b3, t3, u3, h3 = get(vids[0], rng="bytes=0-65535")
            test = {"item": it["id"], "title": it.get("title"), "rights": (d2.get("item", {}) or {}).get("rights_advisory"), "file": vids[0], "http": s3, "bytes": len(b3), "sec": t3, "total_size": h3.get("Content-Range")}
            break
    L["download_test"] = test
    save()

# ---------------- MET
if "met" in which:
    B = "https://collectionapi.metmuseum.org/public/collection/v1.1"
    M = R["met"] = {"dept_cc0_with_images": {}, "query_cc0": {}}
    s, d, t = js(B.replace("v1.1","v1") + "/departments")
    for dep in (d or {}).get("departments", []):
        s, x, t = js(f"{B}/search?departmentId={dep['departmentId']}&hasImages=true&isPublicDomain=true&q=*")
        M["dept_cc0_with_images"][dep["displayName"]] = (x or {}).get("total")
    for q in ["Egypt", "pharaoh", "Greek", "Roman", "Neolithic", "Paleolithic", "prehistoric", "Mesopotamia", "Viking", "medieval", "knight", "Renaissance", "samurai", "Aztec", "map", "New York street", "Paris photograph"]:
        s, x, t = js(f"{B}/search?hasImages=true&isPublicDomain=true&q={urllib.parse.quote(q)}")
        M["query_cc0"][q] = (x or {}).get("total")
    s, x, t = js(f"{B}/search?hasImages=true&isPublicDomain=true&q=pharaoh")
    oid = ((x or {}).get("objectIDs") or [None])[0]
    s, o, t = js(f"{B.replace('v1.1','v1')}/objects/{oid}")
    img = (o or {}).get("primaryImage")
    if img:
        s3, b3, t3, u3, h3 = get(img, rng="bytes=0-65535")
        M["download_test"] = {"objectID": oid, "title": o.get("title"), "date": o.get("objectDate"), "isPublicDomain": o.get("isPublicDomain"), "file": img, "http": s3, "bytes": len(b3), "sec": t3, "total": h3.get("Content-Range")}
    save()

# ---------------- WELLCOME
if "wellcome" in which:
    W = R["wellcome"] = {"works_online": {}, "images": {}}
    for q in ["plague", "Egypt", "ancient Rome", "medieval medicine", "London", "anatomy", "prehistoric", "film"]:
        s, x, t = js("https://api.wellcomecollection.org/catalogue/v2/works?" + urllib.parse.urlencode({"query": q, "availabilities": "online", "pageSize": 1}))
        W["works_online"][q] = (x or {}).get("totalResults")
        s, x, t = js("https://api.wellcomecollection.org/catalogue/v2/images?" + urllib.parse.urlencode({"query": q, "pageSize": 1, "locations.license": "pdm,cc-0,cc-by"}))
        W["images"][q] = (x or {}).get("totalResults")
    s, x, t = js("https://api.wellcomecollection.org/catalogue/v2/works?" + urllib.parse.urlencode({"workType": "f", "availabilities": "online", "pageSize": 1}))
    W["video_works_online(workType=f)"] = (x or {}).get("totalResults")
    s, x, t = js("https://api.wellcomecollection.org/catalogue/v2/images?query=plague&pageSize=1&locations.license=pdm")
    try:
        im = x["results"][0]
        loc = im["locations"][0]
        u = loc["url"].replace("info.json", "full/800,/0/default.jpg")
        s3, b3, t3, u3, h3 = get(u, rng="bytes=0-65535")
        W["download_test"] = {"id": im["id"], "license": loc.get("license", {}).get("id"), "file": u, "http": s3, "bytes": len(b3), "sec": t3, "final_host": urllib.parse.urlparse(u3).netloc}
    except Exception as e:
        W["download_test"] = {"error": str(e)}
    save()

# ---------------- INTERNET ARCHIVE
if "ia" in which:
    def ia(q):
        s, x, t = js("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode({"q": q, "rows": 0, "output": "json"}))
        return (x or {}).get("response", {}).get("numFound")
    I = R["internet_archive"] = {}
    I["prelinger_total"] = ia("collection:prelinger")
    I["prelinger_public_domain_mark"] = ia('collection:prelinger AND licenseurl:*publicdomain*')
    I["movies_publicdomain_licenseurl"] = ia("mediatype:movies AND licenseurl:*publicdomain*")
    I["feature_films"] = ia("collection:feature_films")
    I["newsandpublicaffairs"] = ia("collection:newsandpublicaffairs")
    I["by_decade_movies_pd"] = {str(d): ia(f"mediatype:movies AND licenseurl:*publicdomain* AND year:[{d} TO {d+9}]") for d in range(1890, 1980, 10)}
    I["city_prelinger"] = {c: ia(f'collection:prelinger AND "{c}"') for c in ["New York", "San Francisco", "Chicago", "Los Angeles", "Detroit", "Pittsburgh", "Paris", "London"]}
    I["topic_movies"] = {q: ia(f'mediatype:movies AND ({q})') for q in ["egypt pyramids", "ice age", "roman empire", "medieval", "world war"]}
    # file di prova
    s, x, t = js("https://archive.org/metadata/0002_Tesla_Coil")
    s, x, t = js("https://archive.org/advancedsearch.php?q=collection:prelinger&fl[]=identifier&rows=1&output=json&sort[]=downloads+desc")
    ident = x["response"]["docs"][0]["identifier"] if x else None
    s, m, t = js(f"https://archive.org/metadata/{ident}")
    f = next((f["name"] for f in (m or {}).get("files", []) if f["name"].endswith(".mp4")), None)
    s3, b3, t3, u3, h3 = get(f"https://archive.org/download/{ident}/{urllib.parse.quote(f)}", rng="bytes=0-65535") if f else (None, b"", 0, "", {})
    I["download_test"] = {"identifier": ident, "license": (m or {}).get("metadata", {}).get("licenseurl"), "file": f, "http": s3, "bytes": len(b3), "sec": t3, "final_url_host": urllib.parse.urlparse(u3).netloc, "err": b3[:160].decode("utf8", "replace") if s3 != 206 else None, "servers": [(m or {}).get("d1"), (m or {}).get("d2")]}
    save()

# ---------------- DAVID RUMSEY
if "rumsey" in which:
    D = R["david_rumsey"] = {"search_total": {}}
    for q in ["New York", "Paris", "London", "Rome", "Athens", "Pittsburgh", "ancient world", "Egypt"]:
        s, x, t = js("https://www.davidrumsey.com/luna/servlet/as/search?" + urllib.parse.urlencode({"q": q, "bs": 1}))
        D["search_total"][q] = (x or {}).get("totalResults")
        if q == "New York" and x:
            D["sample_keys"] = list(x.keys())[:12]
            try:
                r0 = x["results"][0]
                D["sample"] = {k: r0.get(k) for k in ("displayName", "urlSize2", "urlSize4", "iiifManifest")}
            except Exception:
                pass
    u = (D.get("sample") or {}).get("urlSize2")
    if u:
        s3, b3, t3, u3, h3 = get(u, rng="bytes=0-65535")
        D["download_test"] = {"file": u, "http": s3, "bytes": len(b3), "sec": t3, "err": b3[:120].decode("utf8", "replace") if s3 not in (200, 206) else None}
    save()

# ---------------- COMMONS (una sola passata, con attesa)
if "commons" in which:
    C = R["commons"] = {}
    for q in ["filetype:video incategory:Films_of_the_1900s", "filetype:video Paris 1900", "filetype:video New York 1900s", "filetype:bitmap Egyptian pyramids", "filetype:bitmap mammoth"]:
        s, x, t = js("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "list": "search", "srsearch": q, "srnamespace": 6, "srlimit": 1, "format": "json"}))
        C[q] = {"http": s, "totalhits": (x or {}).get("query", {}).get("searchinfo", {}).get("totalhits")}
        time.sleep(4)
    save()

R["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
save()
print("ok")
