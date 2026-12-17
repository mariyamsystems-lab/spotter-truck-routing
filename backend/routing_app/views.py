
import json
from datetime import datetime, timezone
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .services import build_plan
def health(request): return JsonResponse({"status":"ok"})
@csrf_exempt
def plan_route(request):
    if request.method!="POST": return JsonResponse({"error":"POST required"},status=405)
    try:
        data=json.loads(request.body or "{}")
        origin=str(data["origin"]).strip(); destination=str(data["destination"]).strip()
        load=float(data.get("load_lb",0)); spacing=float(data.get("spacing_miles",25))
        if spacing not in (10,25,50): raise ValueError("spacing_miles must be 10, 25 or 50")
        if load<0 or load>200000: raise ValueError("load_lb out of range")
        dep_raw=str(data.get("departure") or "")
        departure=datetime.fromisoformat(dep_raw.replace("Z","+00:00")) if dep_raw else datetime.now(timezone.utc)
        if departure.tzinfo is None: departure=departure.replace(tzinfo=timezone.utc)
        return JsonResponse(build_plan(origin,destination,departure.astimezone(timezone.utc),load,spacing))
    except Exception as e:
        return JsonResponse({"error":str(e)},status=400)
