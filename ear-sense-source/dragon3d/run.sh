# Shared shell setup. BLENDER and PYTHON can be set from outside; otherwise both come from the PATH.
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && (pwd -W 2>/dev/null || pwd))"
BL="${BLENDER:-blender}"
PY="${PYTHON:-python}"
bl(){ "$BL" -b --factory-startup -P "$D/dragon.py" -- "$@" 2>&1 | grep -E "RENDERED|Error|Traceback|File |line " ; }
