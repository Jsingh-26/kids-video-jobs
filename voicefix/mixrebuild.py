"""Rebuild a film's finished sound (mix.wav) with the film's own finish.py, stopping before the picture step."""
import sys
film, root, out = sys.argv[1:4]
src = open(f'{root}/films/{film}/finish.py').read().split('# ------------------------------------------------------------------ picture + sound')[0]
sys.argv = ['finish.py', 'none', out]
exec(compile(src, 'finish', 'exec'), {'__file__': f'{root}/films/{film}/finish.py', '__name__': 'x'})
