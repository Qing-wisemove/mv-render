"""故乡 · 西河，东岸两家。116 frames, c07 handles included."""
import os,sys
_base=os.path.dirname(os.path.abspath(__file__))
_i=sys.argv.index('--')+1
sys.argv[_i]=os.path.abspath(sys.argv[_i])
# The set specific to this flight lives in waterside.py and scholar.py.
with open(os.path.join(_base,'flight.py'),encoding='utf-8') as _fp:
    exec(compile(_fp.read(),os.path.join(_base,'flight.py'),'exec'))
