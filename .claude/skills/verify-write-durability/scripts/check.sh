#!/usr/bin/env bash
# Model-check the "200 means stored" promise for PUT against the current apps/backend code.
# Usage: check.sh                          derive CommitAt/DepScope from the code, then run TLC
#        check.sh <CommitAt> <DepScope> [CommitMayFail]
#                                          run TLC for a design you have not written yet
#                                          (CommitMayFail defaults to TRUE; FALSE isolates ReadYourWrites)
# Exit: 0 = all invariants hold, 12 = invariant violated (TLC), 2 = code shape not modeled.
set -euo pipefail

SKILL="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOOLS="$SKILL/.tools"
JAR="$TOOLS/tla2tools.jar"
TLA_VERSION="v1.7.4"
JAR_SHA256="936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88"

if [ ! -f "$JAR" ]; then
  mkdir -p "$TOOLS"
  curl -sSL -o "$JAR" "https://github.com/tlaplus/tlaplus/releases/download/$TLA_VERSION/tla2tools.jar"
fi
echo "$JAR_SHA256  $JAR" | sha256sum -c --quiet - || { echo "tla2tools.jar checksum mismatch" >&2; exit 1; }

MAY_FAIL="TRUE"
if [ $# -ge 2 ]; then
  COMMIT_AT="$1"; DEP_SCOPE="$2"; MAY_FAIL="${3:-TRUE}"
  echo "design check (not derived from code): CommitAt=$COMMIT_AT DepScope=$DEP_SCOPE CommitMayFail=$MAY_FAIL"
else
  derived="$(python "$SKILL/scripts/derive_config.py")" || exit $?
  eval "$derived"
  COMMIT_AT="$CommitAt"; DEP_SCOPE="$DepScope"
  echo "derived from code: $derived"
fi

CFG="$TOOLS/WriteAck.cfg"
cat > "$CFG" <<EOF
CONSTANTS
  Clients = {"c1", "c2"}
  CommitAt = "$COMMIT_AT"
  DepScope = "$DEP_SCOPE"
  CommitMayFail = $MAY_FAIL
SPECIFICATION Spec
INVARIANTS TypeOK AckedPutIsDurable ReadYourWrites
EOF

cd "$SKILL/model"
java -XX:+UseParallelGC -cp "$JAR" tlc2.TLC -config "$CFG" -metadir "$TOOLS/states" -workers auto -cleanup WriteAck.tla
