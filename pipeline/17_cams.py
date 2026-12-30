"""Solved poses + per-shot sun and grade -> cams.json"""
import json
a=json.load(open('data/solve0.json'))['cams']; a.update(json.load(open('data/solve1.json')))
try: a.update(json.load(open('pipeline/pose_overrides.json')))
except FileNotFoundError: pass
try: a.update(json.load(open('data/solve2.json')))
except FileNotFoundError: pass
L=json.load(open('pipeline/looks.json')); json.dump({k:dict(pos=v[:3],yaw=v[3],pitch=v[4],roll=v[5],fov=v[6],**L.get(k,{})) for k,v in sorted(a.items())},open('pipeline/cams.json','w'),indent=1)
