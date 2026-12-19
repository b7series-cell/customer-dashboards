"""Make one customer's data file from the dashboard CSVs in C:\\Claude\\Ads.

Usage:  python make_client_data.py "ONE CALL MGMT, LLC" onecall [csv folder]
Writes private/<slug>.json next to this repo. The private folder is never
committed: only the encrypted copy made by add_user.py goes in data/.
Only rows for the named client are kept, so no other client's data can leak.
"""
import csv, json, pathlib, sys, datetime as dt

ADS = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else r"C:\Claude\Ads")
FILES = {
    "ads_daily": "google_daily.csv", "ad_pages": "google_pages.csv", "ad_places": "google_places.csv",
    "lead_types": "gads_conv_actions.csv", "devices": "gads_device.csv", "hours": "gads_hour_day.csv",
    "search_terms": "gads_search_terms.csv", "pmax_terms": "gads_pmax_terms.csv",
    "site_daily": "ga_daily.csv", "site_channels": "ga_channels.csv", "site_ai": "ga_ai.csv",
    "site_pages": "ga_pages.csv", "site_cities": "ga_geo.csv",
}
DROP = {"client", "account", "platform", "site", "country", "lat", "lon", "match_type", "status", "category", "channel_group_x"}


def num(v):
    try:
        f = float(v)
        return int(f) if f.is_integer() and "." not in v else round(f, 2)
    except ValueError:
        return v


def main(client, slug):
    out = {"client": client, "made": dt.date.today().isoformat()}
    for key, name in FILES.items():
        with open(ADS / name, encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        col = "client" if rows and "client" in rows[0] else "account"
        rows = [r for r in rows if r.get(col) == client]
        if key == "site_cities":
            rows = [r for r in rows if int(r["sessions"]) >= 2]
        cols = [c for c in (rows[0].keys() if rows else []) if c not in DROP]
        # Columnar form keeps the file small: {"cols": [...], "rows": [[...], ...]}
        out[key] = {"cols": cols, "rows": [[num(r[c]) for c in cols] for r in rows]}
        print(f"{key:14} {len(rows):5} rows")
    dest = pathlib.Path(__file__).resolve().parent.parent / "private"
    dest.mkdir(exist_ok=True)
    (dest / f"{slug}.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print("wrote", dest / f"{slug}.json")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
