# Offline test of notebooks/01_data_collection.ipynb: fake EPIAS and Open-Meteo services.
#
# What it is: fake versions of the EPIAS login and real-time consumption service and of the
# Open-Meteo Historical Weather API. They replace requests.post / requests.get, so the
# collection code can be tested without an EPIAS account and without network access.
#
# How to use it: paste this file as a cell right after the setup cell of
# notebooks/01_data_collection.ipynb (Section 0, the cell that defines ROOT and PAUSE_S)
# and run all. Use a copy of the project folder without the downloaded raw files: when the
# raw files are present, the notebook reads them and downloads nothing. The 2024 manual
# export (data/raw/epias_manual_export/) must be present, because the fake values come from it.
# The fake services simulate paging, an expired login ticket, a missing hour, a zero value
# and an empty weather value; the checks in Section 5 of the notebook report them.
#
# It is NOT used for the real collection. The collection run of 10 Dec 2026 used the real
# services (notebooks/01_data_collection_colab_run.ipynb).
#
# MOCK for offline testing only: replaces requests.post/get with fake EPİAŞ and Open-Meteo services.
import json as _json, calendar as _cal, random as _rnd
import pandas as _pd
import requests as _requests

_excel = _pd.read_excel(ROOT / "data" / "raw" / "epias_manual_export" / "Gercek_Zamanli_Tuketim-01012024-31122024.xlsx")
_excel_map = {ts: v for ts, v in zip(_excel.iloc[:, 0], _excel.iloc[:, -1])}
_state = {"tgt_calls": 0, "rtc_calls": 0}

class _Resp:
    def __init__(self, status, text="", js=None):
        self.status_code, self.text, self._js = status, text, js
    def json(self): return self._js
    def raise_for_status(self):
        if self.status_code >= 400: raise _requests.HTTPError(f"HTTP {self.status_code}")

def _items_for(body):
    start = _pd.Timestamp(body["startDate"]).tz_convert("Europe/Istanbul").tz_localize(None)
    end = _pd.Timestamp(body["endDate"]).tz_convert("Europe/Istanbul").tz_localize(None)
    out = []
    for ts in _pd.date_range(start, end, freq="h"):
        if ts == _pd.Timestamp("2022-03-15 04:00"):  # simulate one missing hour
            continue
        v = _excel_map.get(ts, round(30000 + _rnd.random() * 15000, 2))
        if ts == _pd.Timestamp("2023-07-01 02:00"):
            v = 0.0                                  # simulate a zero value
        iso = ts.strftime("%Y-%m-%dT%H:%M:%S+03:00")
        out.append({"date": iso, "time": iso, "consumption": v})
    return out

def _fake_post(url, data=None, json=None, headers=None, timeout=None):
    if "cas/v1/tickets" in url:
        _state["tgt_calls"] += 1
        return _Resp(201, "TGT-fake-%d" % _state["tgt_calls"])
    _state["rtc_calls"] += 1
    if _state["rtc_calls"] == 3:
        return _Resp(401)                            # simulate expired ticket once
    items = _items_for(json)
    # simulate paging for March 2024: 500 items per page
    if json["startDate"].startswith("2024-03"):
        num = (json.get("page") or {}).get("number", 1)
        chunk = items[(num - 1) * 500: num * 500]
        return _Resp(200, js={"items": chunk, "page": {"number": num, "size": 500, "total": len(items)}})
    return _Resp(200, js={"items": items, "page": {"number": 1, "size": len(items), "total": len(items)}})

def _fake_get(url, params=None, timeout=None):
    times = _pd.date_range(params["start_date"] + " 00:00", params["end_date"] + " 23:00", freq="h")
    hourly = {"time": [t.strftime("%Y-%m-%dT%H:%M") for t in times]}
    for v in params["hourly"].split(","):
        hourly[v] = [round(_rnd.random() * 30, 1) for _ in times]
    hourly["temperature_2m"][10] = None             # simulate one missing value
    return _Resp(200, js={"latitude": params["latitude"], "longitude": params["longitude"],
                          "timezone": params["timezone"], "hourly": hourly})

_requests.post, _requests.get = _fake_post, _fake_get
requests.post, requests.get = _fake_post, _fake_get
PAUSE_S = 0
print("MOCK ACTIVE")
