"""Generate exact archived instances using externally obtained Cornell Trivago data."""
from pathlib import Path
import sys, json, hashlib, importlib.util
root=Path(__file__).resolve().parent
real=root.parent/'real'
spec=importlib.util.spec_from_file_location('prep',real/'preprocess_real.py')
prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
if len(sys.argv)!=2: raise SystemExit('Usage: python3 recreate_inputs.py /path/to/trivago-clicks.zip')
work=root/'work'; prep.process(sys.argv[1],'trivago-clicks',work)
seed=real/'real/trivago-clicks/R_seed200.txt'
expected=json.loads((root/'input_sha256.json').read_text())
for mode,en,ed in [(5,1,10),(5,1,4),(5,1,1),(6,1,2)]:
    p=prep.make_instances(work,mode,en,ed,seeds=seed)
    if hashlib.sha256(p.read_bytes()).hexdigest()!=expected[p.name]: raise SystemExit('Input mismatch: '+p.name)
    d=root/'instances';d.mkdir(exist_ok=True);(d/p.name).write_bytes(p.read_bytes())
    print('Verified',p.name)
