"""Load the frame plan's YAML block, quoting free-text scalars that contain colons."""
import re, yaml, os

def load(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'plan.md')):
    t = open(path).read()
    block = re.search(r"```yaml\n(.*?)```", t, re.S).group(1)
    out = []
    for line in block.splitlines():
        m = re.match(r'^(\s+(?:- )?)(purpose|gag|path|music|camera|note|move|light): (.*)$', line)
        if m and not (m.group(3).startswith(('{', '[')) or (m.group(3)[:1] in '"\'' and m.group(3).endswith(m.group(3)[:1]) and len(m.group(3)) > 1)):
            v = m.group(3).replace('"', '\\"')
            line = f'{m.group(1)}{m.group(2)}: "{v}"'
        out.append(line)
    return yaml.safe_load('\n'.join(out))
