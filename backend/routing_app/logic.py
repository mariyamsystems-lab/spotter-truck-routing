
import math
LEVELS=["Low","Moderate","High","Severe","No Travel"]
def classify(value, thresholds):
    # thresholds upper bounds for Low, Moderate, High, Severe; >= last-ish handled per PDF tables
    for i,t in enumerate(thresholds):
        if value < t: return i
    return 4
def weather_risk(wind_mph, rain_in_hr, snow_in_hr, load_lb):
    wind = 0 if wind_mph <25 else 1 if wind_mph<35 else 2 if wind_mph<45 else 3 if wind_mph<55 else 4
    rain = 0 if rain_in_hr <0.10 else 1 if rain_in_hr<=0.25 else 2 if rain_in_hr<=0.50 else 3 if rain_in_hr<=1.00 else 4
    snow = 0 if snow_in_hr <0.5 else 1 if snow_in_hr<=1.0 else 2 if snow_in_hr<=2.0 else 3 if snow_in_hr<=3.0 else 4
    level=max(wind,rain,snow)
    # Load rules from assessment
    if wind_mph>=55: level=4
    elif 45 <= wind_mph <55 and load_lb>30000: level=4
    elif 35 <= wind_mph <45 and load_lb>40000: level=max(level,3)
    return level
def haversine_mi(a,b):
    # a,b [lon,lat]
    R=3958.8; p1,p2=math.radians(a[1]),math.radians(b[1])
    dp=math.radians(b[1]-a[1]); dl=math.radians(b[0]-a[0])
    h=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*R*math.asin(math.sqrt(h))
def sample_checkpoints(coords, spacing_mi, duration_sec):
    """Return checkpoints at start, every spacing, and destination. ETA proportional to distance."""
    if len(coords)<2: raise ValueError("Route geometry too short")
    seg=[haversine_mi(coords[i],coords[i+1]) for i in range(len(coords)-1)]
    total=sum(seg)
    targets=[]
    d=0.0
    while d<total:
        targets.append(d); d+=spacing_mi
    if not targets or abs(targets[-1]-total)>1e-6: targets.append(total)
    out=[]; acc=0.0; idx=0
    for target in targets:
        while idx<len(seg)-1 and acc+seg[idx]<target:
            acc+=seg[idx]; idx+=1
        s=seg[idx] if idx<len(seg) else 0
        frac=0 if s==0 else min(1,max(0,(target-acc)/s))
        lon=coords[idx][0]+(coords[idx+1][0]-coords[idx][0])*frac
        lat=coords[idx][1]+(coords[idx+1][1]-coords[idx][1])*frac
        out.append({"lat":lat,"lon":lon,"mile":round(target,2),"eta_offset_sec":int(duration_sec*(target/total if total else 0))})
    return out,total
def summarize(checkpoints, spacing_mi):
    # Each checkpoint represents following segment (last represents previous spacing approx capped in caller via segment_miles)
    severe=sum(c.get("segment_miles",spacing_mi) for c in checkpoints if c["risk_level"]==3)
    no_travel=sum(c.get("segment_miles",spacing_mi) for c in checkpoints if c["risk_level"]==4)
    high=sum(c.get("segment_miles",spacing_mi) for c in checkpoints if c["risk_level"]==2)
    avg=sum(c["risk_level"] for c in checkpoints)/max(1,len(checkpoints))
    return {"severe_miles":round(severe,1),"no_travel_miles":round(no_travel,1),"high_miles":round(high,1),"average_risk":round(avg,3),"max_risk":LEVELS[max(c["risk_level"] for c in checkpoints)] if checkpoints else "Low"}
def recommendation_key(route):
    s=route["summary"]
    return (s["no_travel_miles"],s["severe_miles"],s["high_miles"],s["average_risk"],route["duration_sec"])
