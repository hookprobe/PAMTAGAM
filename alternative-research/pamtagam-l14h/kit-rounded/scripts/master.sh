cd "$(dirname "$0")"
SCALE=${SCALE:-30} OUT=$2 python3 ../../solidcraft/scripts/build_l14h_master.py <(python3 -c "import json;print(json.dumps(json.load(open('renames.json'))+json.load(open('$1'))))")
