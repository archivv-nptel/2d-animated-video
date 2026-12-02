"""Temporary visual-only exposure sheet for fast look review; never used for the movie."""
import json
from pathlib import Path
ep=json.loads(Path('script/episodes_01_en.json').read_text())
out=Path('audio');out.mkdir(exist_ok=True)
lines=[];exp={}
for sc in ep['scenes']:
    size=(sc['out_frame']-sc['in_frame'])//len(sc['shots'])
    for i,sh in enumerate(sc['shots']):
        start=sc['in_frame']+i*size+12;end=sc['in_frame']+(i+1)*size-12;n=end-start
        lines.append(dict(id=sh['id'],speaker=sh['speaker'],start_frame=start,end_frame=end))
        exp[sh['id']]=dict(mouth=''.join('XABCDX'[j//5%6] for j in range(n)),stress=[40]*n)
(out/'timing.json').write_text(json.dumps(dict(lines=lines,total_frames=ep['scenes'][-1]['out_frame'],fps=24)))
(out/'exposures.json').write_text(json.dumps(dict(lines=exp,blinks={k:list(range(40,ep['scenes'][-1]['out_frame'],85)) for k in 'JWG'})))
(out/'cues.json').write_text('[]')
