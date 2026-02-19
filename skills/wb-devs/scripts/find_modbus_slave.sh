#!/usr/bin/env bash
set -euo pipefail

BUS_ARG="${1:-}"
BAUD="${2:-9600}"
NUM="${3:-1}"

PARITY="${PARITY:-none}"
STOPBITS="${STOPBITS:-2}"
TIMEOUT_MS="${TIMEOUT_MS:-50}" # modbus_client -o (ms)

if [[ -z "${BUS_ARG}" ]]; then
  cat <<'USAGE'
Usage:
  find_modbus_slave.sh <bus|dev> [baud] [num_devices]

Examples:
  ./find_modbus_slave.sh 1
  ./find_modbus_slave.sh /dev/ttyRS485-2 115200 5
  PARITY=none STOPBITS=2 TIMEOUT_MS=50 ./find_modbus_slave.sh 1 9600 3

Notes:
  - Brute-force scan 1..246 by reading model (input regs 200..).
  - If you expect a specific slave ID, a direct read is more reliable/faster.
USAGE
  exit 2
fi

case "${BUS_ARG}" in
  1) BUS="/dev/ttyRS485-1" ;;
  2) BUS="/dev/ttyRS485-2" ;;
  m1) BUS="/dev/ttyMOD1" ;;
  m2) BUS="/dev/ttyMOD2" ;;
  *) BUS="${BUS_ARG}" ;;
esac

modbus_read() {
  local a="$1" r="$2" c="$3"
  modbus_client -mrtu -p"${PARITY}" -s"${STOPBITS}" "${BUS}" -b"${BAUD}" -a"${a}" -t0x03 -r"${r}" -c"${c}" -o"${TIMEOUT_MS}" \
    | awk -F'Data:' '/Data:/ {gsub(/[[:space:]]/,"",$2); print $2}'
}

modbus_text_from_hex_words() {
  echo -e "$(
    echo "$*" \
      | sed 's/0x0000/0x0020/g' \
      | sed 's/0x//g' \
      | sed 's/\\(..\\)\\(..\\)/x\\2x\\1/g' \
      | sed 's/x00//g' \
      | sed 's/x/\\\\x/g'
  )"
}

modbus_text() {
  modbus_text_from_hex_words "$(modbus_read "$1" "$2" "$3")"
}

found=0
for ((a=1; a<247; a++)); do
  printf "\r%3d" "${a}"
  model="$(modbus_text "${a}" 200 6 || true)"
  if [[ -n "${model}" ]]; then
    sig="$(modbus_text "${a}" 290 12 || true)"
    ver="$(modbus_text "${a}" 250 16 || true)"
    br="$(modbus_text "${a}" 220 28 || true)"
    boot_ver="$(modbus_text "${a}" 330 7 || true)"
    printf "\r%3d  %s | %s | %s | %s | %s\n" "${a}" "${model}" "${sig}" "${ver}" "${boot_ver}" "${br}"
    found=$((found + 1))
    if (( found >= NUM )); then
      echo "All ${found} devices found"
      exit 0
    fi
  fi
done

echo
echo "Done. Found ${found} of ${NUM} devices"

