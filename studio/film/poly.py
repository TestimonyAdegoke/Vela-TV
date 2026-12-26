"""Fetches scenery from polyhaven.com (CC0) into kit/ph. Stops at 1.4 GB."""
import json,os,sys,urllib.request,concurrent.futures as cf,threading
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit','ph'); CAP=1.4e9
def req(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'film-kit'}),timeout=120)
MODELS={'1k':'''island_tree_01 island_tree_02 quiver_tree_01 searsia_burchellii searsia_lucida shrub_01 shrub_02 shrub_03 shrub_04 grass_medium_01 grass_medium_02 grass_bermuda_01 flower_gazania
 flower_heliophila flower_ursinia dandelion_01 celandine_01 fern_02 periwinkle_plant namaqualand_boulders_01 namaqualand_boulder_02 namaqualand_boulder_05 namaqualand_cliff_01 namaqualand_cliff_02 namaqualand_rocks_01
 namaqualand_stones_01 coastal_cliff_01 rock_face_01 rock_face_02 rock_moss_set_01 sand_rocks_small_01 boulder_01 stone_01 ceramic_vase_01 ceramic_vase_03 ceramic_vase_04 antique_ceramic_vase_01 jug_01
 wicker_basket_01 wicker_basket_02 wooden_bucket_01 wooden_bucket_02 wooden_barrels_01 wooden_crate_01 wooden_bowl_01 wooden_stool_01 wooden_ladder wooden_lantern_01 brass_goblets treasure_chest stone_fire_pit
 WoodenTable_01 wooden_table_02 tree_small_02 dead_tree_trunk pachira_aquatica_01 calathea_orbifolia_01 anthurium_botany_01 wooden_hammer_01 handsaw_wood lion_head food_pomegranate_01'''.split()}
TEX='''aerial_sand sand_01 coast_sand_01 sandy_gravel_02 gravelly_sand dry_ground_rocks rocky_terrain_02 aerial_grass_rock leafy_grass sparse_grass forrest_ground_01 brown_mud_dry withered_grass
 clay_plaster rough_plaster_03 plastered_stone_wall white_sandstone_bricks sandstone_blocks_05 rustic_stone_wall large_sandstone_blocks_01 stone_wall_04
 weathered_brown_planks wood_planks dark_wooden_planks brown_planks_03 thatch_roof_angled rough_linen wool_boucle poly_wool_herringbone fabric_leather_02 bark_brown_02 palm_tree_bark rock_face_03'''.split()
HDR=['clarens_night_01','dikhololo_night','aarfontein_dawn','bloem_field_sunrise','citrus_orchard_puresky','belfast_sunset_puresky','drackenstein_quarry_puresky','evening_field']
lock=threading.Lock(); tot=[0]; jobs=[]
def files(k):
    try: return json.load(req('https://api.polyhaven.com/files/'+k))
    except Exception as e: print('no',k,e); return None
def plan():
    with cf.ThreadPoolExecutor(8) as ex:
        ms=MODELS['1k']; 
        for k,f in zip(ms,ex.map(files,ms)):
            if f:
                g=f['gltf']['1k']['gltf']; jobs.append((f'm/{k}/{k}.gltf',g['url'],g['size'])); jobs.extend((f'm/{k}/{p}',v['url'],v['size']) for p,v in g['include'].items())
        for k,f in zip(TEX,ex.map(files,TEX)):
            if f:
                for m,n in(('Diffuse','c'),('nor_gl','n'),('Rough','r'),('Displacement','d')):
                    if m in f: v=f[m]['2k']['jpg']; jobs.append((f't/{k}_{n}.jpg',v['url'],v['size']))
        for k,f in zip(HDR,ex.map(files,HDR)):
            if f: v=f['hdri']['4k' if 'puresky' in k or 'night' in k else '2k']['hdr']; jobs.append((f'h/{k}.hdr',v['url'],v['size']))
def one(j):
    p=os.path.join(OUT,*j[0].split('/')); os.makedirs(os.path.dirname(p),exist_ok=True)
    if os.path.exists(p) and os.path.getsize(p)==j[2]: return
    for _ in range(3):
        try: open(p,'wb').write(req(j[1]).read()); return
        except Exception as e: err=e
    print('failed',j[0],err)
plan(); s=sum(j[2] for j in jobs); print(len(jobs),'files',round(s/1e6),'MB')
big={}
for j in jobs: k=j[0].split('/')[1]; big[k]=big.get(k,0)+j[2]
print(sorted(((round(v/1e6),k) for k,v in big.items()),reverse=True)[:14])
if s>CAP: sys.exit('over the limit')
if 'go' in sys.argv:
    with cf.ThreadPoolExecutor(10) as ex: list(ex.map(one,jobs))
    print('done')
