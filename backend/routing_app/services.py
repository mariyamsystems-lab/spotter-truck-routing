
import json, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from .logic import LEVELS, sample_checkpoints, summarize, weather_risk, recommendation_key
UA={"User-Agent":"SpotterAssessment/1.0 (educational)"}
def get_json(url):
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=25) as r: return json.load(r)
def geocode(place):
    q=urllib.parse.urlencode({"q":place,"format":"jsonv2","limit":1})
    data=get_json(f"https://nominatim.openstreetmap.org/search?{q}")
    if not data: raise ValueError(f"Could not geocode: {place}")
    return float(data[0]["lat"]),float(data[0]["lon"]),data[0].get("display_name",place)
def osrm_routes(origin,destination):
    # origin/destination (lat,lon)
    coords=f"{origin[1]},{origin[0]};{destination[1]},{destination[0]}"
    q=urllib.parse.urlencode({"alternatives":3,"overview":"full","geometries":"geojson","steps":"false"})
    data=get_json(f"https://router.project-osrm.org/route/v1/driving/{coords}?{q}")
    if data.get("code")!="Ok" or not data.get("routes"): raise ValueError("No driving route found")
    return data["routes"][:3]
def fetch_weather(lat,lon,departure):
    start=(departure-timedelta(days=1)).date().isoformat(); end=(departure+timedelta(days=3)).date().isoformat()
    q=urllib.parse.urlencode({"latitude":lat,"longitude":lon,"hourly":"wind_speed_10m,rain,snowfall","wind_speed_unit":"mph","precipitation_unit":"inch","timezone":"UTC","start_date":start,"end_date":end})
    data=get_json(f"https://api.open-meteo.com/v1/forecast?{q}")
    h=data["hourly"]; out={}
    for i,t in enumerate(h["time"]):
        dt=datetime.fromisoformat(t).replace(tzinfo=timezone.utc)
        # precipitation_unit=inch means Open-Meteo already returns rain and snowfall in inches.
        out[dt]={"wind_mph":h["wind_speed_10m"][i] or 0,"rain_in_hr":h["rain"][i] or 0,"snow_in_hr":h["snowfall"][i] or 0}
    return out
def nearest_weather(series,when):
    hour=when.replace(minute=0,second=0,microsecond=0)
    if hour in series: return series[hour]
    # nearest available
    key=min(series,key=lambda x:abs((x-when).total_seconds()))
    return series[key]
def build_plan(origin_name,destination_name,departure,load_lb,spacing_mi):
    o=geocode(origin_name); d=geocode(destination_name)
    raw=osrm_routes(o,d)
    routes=[]
    # First sample all checkpoints to fetch weather concurrently, de-duplicated by rounded coords
    prepared=[]
    for ri,r in enumerate(raw):
        coords=r["geometry"]["coordinates"]
        distance_mi=r["distance"]/1609.344
        # Cap checkpoints for API/performance while honouring requested spacing on normal routes
        effective=max(spacing_mi, distance_mi/48) if distance_mi else spacing_mi
        cps,total=sample_checkpoints(coords,effective,r["duration"])
        for i,c in enumerate(cps):
            nxt=cps[i+1]["mile"] if i+1<len(cps) else c["mile"]
            prev=cps[i-1]["mile"] if i else c["mile"]
            c["segment_miles"]=round((nxt-c["mile"]) if i+1<len(cps) else (c["mile"]-prev),2)
        prepared.append((r,coords,cps,effective))
    unique={}
    for _,_,cps,_ in prepared:
        for c in cps: unique[(round(c["lat"],3),round(c["lon"],3))]=(c["lat"],c["lon"])
    with ThreadPoolExecutor(max_workers=12) as ex:
        series_list=list(ex.map(lambda p:fetch_weather(p[0],p[1],departure),unique.values()))
    weather=dict(zip(unique.keys(),series_list))
    for ri,(r,coords,cps,effective) in enumerate(prepared):
        for c in cps:
            series=weather[(round(c["lat"],3),round(c["lon"],3))]
            eta=departure+timedelta(seconds=c["eta_offset_sec"])
            w=nearest_weather(series,eta)
            level=weather_risk(w["wind_mph"],w["rain_in_hr"],w["snow_in_hr"],load_lb)
            c.update({**{k:round(v,2) for k,v in w.items()},"eta":eta.isoformat(),"risk_level":level,"risk":LEVELS[level]})
            # 0-48h heatmap risk at departure+offset (absolute forecast time)
            hourly=[]
            for offset in range(49):
                ww=nearest_weather(series,departure+timedelta(hours=offset))
                hourly.append(weather_risk(ww["wind_mph"],ww["rain_in_hr"],ww["snow_in_hr"],load_lb))
            c["hourly_risk"]=hourly
        route={"id":ri,"distance_miles":round(r["distance"]/1609.344,1),"duration_sec":int(r["duration"]),"duration_hours":round(r["duration"]/3600,2),"geometry":[[lat,lon] for lon,lat in coords],"checkpoints":cps,"effective_spacing_miles":round(effective,1)}
        route["summary"]=summarize(cps,effective)
        routes.append(route)
    recommended=min(range(len(routes)),key=lambda i:recommendation_key(routes[i]))
    return {"origin":{"name":o[2],"lat":o[0],"lon":o[1]},"destination":{"name":d[2],"lat":d[0],"lon":d[1]},"departure":departure.isoformat(),"load_lb":load_lb,"spacing_miles":spacing_mi,"routes":routes,"recommended_route_id":recommended,"notes":"OSRM may return fewer than 3 distinct alternatives for some origin/destination pairs; all returned alternatives are shown."}
