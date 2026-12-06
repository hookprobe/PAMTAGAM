set -e
C=${SOLIDCRAFT:-solidcraft-cli}
rm -f layer2_names.json nb_names.json
get() { python3 -c "import json,sys; o=json.load(open('out.json')); r=o['results'] if isinstance(o,dict) else o; x=[x for x in r if x.get('name')==sys.argv[1]][0]; json.dump(x['created_bodies'],open(sys.argv[2],'w'))" "$1" "$2"; }
python3 build_l14h_complex.py 3 && $C run full.json --results --json-out out.json >/dev/null 2>e.txt || { tail -2 e.txt; exit 1; }; get 'Layer 2 mirror' layer2_names.json
python3 build_l14h_complex.py 4 && $C run full.json --results --json-out out.json >/dev/null 2>e.txt || { tail -2 e.txt; exit 1; }; get 'Neighbour ring' nb_names.json
python3 build_l14h_complex.py 5 && $C run full.json --results --json-out out.json >/dev/null 2>e.txt || { tail -2 e.txt; exit 1; }; get 'Six neighbour rings' ring6_names.json
