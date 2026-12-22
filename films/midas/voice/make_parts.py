"""parts_plain.py -> scripts/myths-midas-pN.txt (one file per part). python make_parts.py PATH/parts_plain.py"""
import sys, os, importlib.util
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
s = importlib.util.spec_from_file_location('p', sys.argv[1]); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
for i, (c, t) in enumerate(m.PARTS_PLAIN, 1): open(f'{R}/scripts/myths-midas-p{i}.txt', 'w', encoding='utf-8').write(t + '\n')
print(i, 'parts written; delete any higher-numbered files by hand if the script got shorter')
