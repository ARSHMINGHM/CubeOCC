"""Current-project counterexamples, independent of commit author.

Sender probes call real code. Guard/warp probes are explicitly arithmetic or
control models of the current source, NOT HDL simulation.
"""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent

def load(name,relative):
 spec=importlib.util.spec_from_file_location(name,ROOT/relative)
 mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod;spec.loader.exec_module(mod);return mod

def main():
 mapper=load('review_mapper','sender/cubeocc_frame_mapper.py')
 player=load('review_player','sender/cubeocc_frame_player.py')
 enc=load('review_encoder','sender/cubeocc_sender_gui.py')
 checker=load('review_bit_checker','sender/Testing/check_sender_bitstream.py')
 results=[]
 with tempfile.TemporaryDirectory(prefix='general_',dir=OUT) as temp:
  temp=Path(temp);bits=temp/'payload.bin';meta=bits.with_suffix('.json')
  bits.write_bytes(b'\xa5'*32);meta.write_text(json.dumps({'output_bits':256}),encoding='ascii')
  frames,manifest=mapper.write_frames(bits,meta,temp/'repeat',8,8,(0,1),image_mode='all')
  old=json.loads(manifest.read_text());images=manifest.parent/old['image_dir']
  assert old['data_frames']==5
  bits.write_bytes(b'\xa5');meta.write_text(json.dumps({'output_bits':8}),encoding='ascii')
  frames,manifest=mapper.write_frames(bits,meta,temp/'repeat',8,8,(0,1),image_mode='all')
  new=json.loads(manifest.read_text());discovered=player.discover_frames(images)
  assert new['total_frames']==3 and len(discovered)>new['total_frames']
  results.append({'id':'G05','evidence_type':'actual mapper plus actual player discovery',
                  'expected_frames':new['total_frames'],'discovered_frames':len(discovered),
                  'filenames':[f.path.name for f in discovered],
                  'problem':'Regenerating a shorter transfer leaves old DATA/END PNGs in the player input.'})
  a,am=mapper.write_frames(bits,meta,temp/'clk',8,8,(0,1))
  b,bm=mapper.write_frames(bits,meta,temp/'clk',8,8,(1,1))
  assert a==b and am==bm
  results.append({'id':'G06','evidence_type':'actual mapper calls',
                  'same_frames_path':a.name,'same_manifest_path':am.name,
                  'final_clk':json.loads(bm.read_text())['clk_cell'],
                  'problem':'Distinct configurable CLK coordinates share one output variant and overwrite each other.'})
  # Same bitstream, all-equal first payload ends up as white DATA on second frame.
  # That is reserved by the protocol but handled contextually by receiver; no
  # additional finding is made solely from this observation.
  mode=next(m for m in enc.ECC_MODES if m.slug=='extended_hamming_8_4')
  original=[1,0,1,0];coded,metadata=enc.encode_bits(original,mode)
  coded[-1]^=1
  ok,message=checker.check_hamming(original,coded,metadata)
  assert ok
  results.append({'id':'G13','evidence_type':'actual encoder and clean-file checker',
                  'flipped_bit':'overall parity bit of Extended Hamming (8,4)',
                  'checker_passed':ok,'message':message,
                  'problem':'The supposedly clean-file check accepts an invalid overall parity bit.'})
 # Counterexample to the exact integer conditions at grid guard lines 86-102.
 guard=(ROOT/'rtl/grid_corner_frame_guard.sv').read_text()
 assert 'frame_average_calc >= START_MIN_AVG' in guard
 assert '&& bl_average_calc >= (dynamic_white_threshold >> 1)' in guard
 start_data=[255 if i<32 or i in (56,63) else 0 for i in range(64)]
 start_data[1]=0
 avg=sum(start_data)//64
 minimum=min(start_data[i] for i in (0,7,56,63))
 assert avg>=96 and minimum>=96 and any(v==0 for v in start_data)
 results.append({'id':'G03','evidence_type':'arithmetic counterexample to current RTL predicates; not simulation',
                 'frame_average':avg,'min_corner':minimum,'is_all_white':False,
                 'guard_start_predicate':True,'problem':'A legitimate mixed DATA grid qualifies as START while idle.'})
 malformed_end=[255 if i in (0,1,7,56) else 0 for i in range(64)]
 threshold=(255*5)>>3;half=threshold>>1;avg=sum(malformed_end)//64
 end=(avg<half and malformed_end[63]<half and all(malformed_end[i]>=half for i in (0,7,56)))
 assert end and malformed_end[1]==255
 results.append({'id':'G04','evidence_type':'arithmetic counterexample to current RTL predicates; not simulation',
                 'frame_average':avg,'threshold':threshold,'clk':1,'br':0,
                 'guard_end_predicate':end,'problem':'CLK-on invalid END terminates an active transfer.'})
 # First pixel on the same input clock as falling VSYNC, after an earlier frame.
 pixels=160*120;addr=pixels;captured=0
 for index in range(pixels):
  old=addr
  if old<pixels:captured+=1
  if index==0:addr=0
  if old<pixels:addr=old+1
 assert addr==pixels-1 and captured==pixels-1
 results.append({'id':'G10','evidence_type':'counter/address transition model from current RTL; not simulation',
                 'input_pixels':pixels,'captured_pixels':captured,'final_write_addr':addr,
                 'warp_launch_condition':addr>=pixels,
                 'problem':'SOF overlapping the first pixel loses it and prevents warp launch on later frames.'})
 # Physical input advances during iterative output, but tracker is independent.
 warp=(ROOT/'rtl/projective_warp_160x120.sv').read_text()
 pipeline=(ROOT/'rtl/roi_warp_grid_pipeline.sv').read_text()
 assert 'state == WAIT_FRAME && !in_vsync && in_href && write_addr < PIXELS' in warp
 assert '.busy(warp_busy)' in pipeline and '.vsync(cam_vsync)' in pipeline
 results.append({'id':'G01','evidence_type':'source contract check only',
                 'problem':'Capture accepts pixels only in WAIT_FRAME; busy is not camera backpressure.'})
 (OUT/'general_reproduction_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
 for r in results:print(r['id'],r['evidence_type'])

if __name__=='__main__':main()
