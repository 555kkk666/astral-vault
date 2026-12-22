from pathlib import Path
import subprocess,hashlib,json,concurrent.futures
base=Path(__file__).parent/'assets'
base.mkdir(exist_ok=True)
def grab(p,item):
 p.parent.mkdir(exist_ok=True,parents=True)
 for i in range(4):
  if p.exists() and ('md5' not in item or hashlib.md5(p.read_bytes()).hexdigest()==item['md5']):return p
  subprocess.run(['curl.exe','-fLsS','--max-time','100',item['url'],'-o',str(p)])
 if p.exists() and ('md5' not in item or hashlib.md5(p.read_bytes()).hexdigest()==item['md5']):return p
 raise RuntimeError(p)
def get(asset):
 k,size=asset.split(':')
 j=json.loads(grab(base/(k+'.json'),{'url':'https://api.polyhaven.com/files/'+k}).read_text())
 if size=='model':
  inf=j['gltf']['1k']['gltf']
  grab(base/k/(k+'.gltf'),inf)
  for f,item in inf['include'].items():
   grab(base/k/f,item)
 else:
  for typ in ['Diffuse','nor_gl','Rough']:
   item=j[typ][size]['jpg']
   grab(base/(k+'_'+typ+'.jpg'),item)
 print('OK',asset,flush=True)
with concurrent.futures.ThreadPoolExecutor(6) as pool:
 jobs=[pool.submit(get,x) for x in 'worn_asphalt:4k japanese_wooden_wall:2k plastered_wall_02:2k concrete_wall_004:2k rectangular_facade_tiles:2k painted_metal_shutter:2k wood_table_001:2k exterior_aircon_unit:model water_manhole_cover:model utility_box_01:model potted_plant_02:model plastic_crate_02:model standing_chalkboard_01:model'.split()]
 for job in jobs:
  if job.exception():print('ERROR',repr(job.exception()))
