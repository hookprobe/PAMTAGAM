set -e
cd "$(dirname "$0")"; SC=${SOLIDCRAFT:-/root/.cache/solidcraft/cli/0.56.0/solidcraft-cli}
python3 kitA_sc.py kA.json
bash master.sh kA.json fA.json
$SC run fA.json --results --json-out oA.json --save kitA_halfA.sc >/dev/null 2>e.txt || { tail -c 400 e.txt; exit 1; }
python3 cmp.py oA.json kA_expect.json
python3 fitgen.py
$SC run fit.json --in kitA_halfA.sc --results --json-out fit_out.json >/dev/null 2>e.txt || { tail -c 400 e.txt; exit 1; }
$SC run tripod.json --in kitA_halfA.sc --results --json-out tri_out.json --save kitA_tripod.sc >/dev/null 2>e.txt || { tail -c 400 e.txt; exit 1; }
python3 fitreport.py
echo done
