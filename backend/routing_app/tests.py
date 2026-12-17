
from datetime import datetime, timezone
from unittest.mock import patch
from django.test import SimpleTestCase
from .logic import weather_risk,sample_checkpoints,recommendation_key
from .services import fetch_weather
class RiskTests(SimpleTestCase):
 def test_wind_thresholds(self):
  self.assertEqual(weather_risk(24,0,0,0),0);self.assertEqual(weather_risk(25,0,0,0),1);self.assertEqual(weather_risk(55,0,0,0),4)
 def test_rain_snow(self):
  self.assertEqual(weather_risk(0,0.6,0,0),3);self.assertEqual(weather_risk(0,0,3.1,0),4)
 def test_load_rules(self):
  self.assertEqual(weather_risk(46,0,0,30001),4);self.assertEqual(weather_risk(46,0,0,30000),3);self.assertEqual(weather_risk(36,0,0,40001),3)
 def test_sampling_eta(self):
  cps,total=sample_checkpoints([[0,0],[1,0]],25,3600)
  self.assertGreater(total,60);self.assertEqual(cps[0]["eta_offset_sec"],0);self.assertEqual(cps[-1]["eta_offset_sec"],3600)
 def test_fetch_weather_keeps_snowfall_in_inches(self):
  payload={"hourly":{"time":["2026-12-16T00:00"],"wind_speed_10m":[10],"rain":[0.1],"snowfall":[2.54]}}
  with patch("routing_app.services.get_json",return_value=payload):
   series=fetch_weather(41.8,-87.6,datetime(2026,12,16,tzinfo=timezone.utc))
  self.assertEqual(series[datetime(2026,12,16,tzinfo=timezone.utc)]["snow_in_hr"],2.54)
 def test_recommendation_prefers_safety(self):
  a={"duration_sec":100,"summary":{"no_travel_miles":0,"severe_miles":0,"high_miles":10,"average_risk":1}}
  b={"duration_sec":50,"summary":{"no_travel_miles":0,"severe_miles":5,"high_miles":0,"average_risk":0}}
  self.assertLess(recommendation_key(a),recommendation_key(b))
