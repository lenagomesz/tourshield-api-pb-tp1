"""Keep upstream jwt_tool config/logs in the disposable lab, without changing its code."""
import argparse
import os.path
from pathlib import Path
import runpy
import sys

parser=argparse.ArgumentParser()
parser.add_argument('--tool',required=True)
parser.add_argument('--state-dir',required=True)
args,remaining=parser.parse_known_args()
directory=Path(args.state_dir).resolve()
directory.mkdir(parents=True,exist_ok=True)
original_expanduser=os.path.expanduser
os.path.expanduser=lambda value:str(directory) if value=='~/.jwt_tool' else original_expanduser(value)
sys.argv=[str(Path(args.tool).resolve()),*remaining]
runpy.run_path(sys.argv[0],run_name='__main__')
