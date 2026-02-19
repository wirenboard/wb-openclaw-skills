#!/usr/bin/env bash
set -euo pipefail

BUS_ARG="${1:-}"
ADDR="${2:-}"
BAUD="${3:-9600}"

# Defaults match the most common WB setup.
PARITY="${PARITY:-none}"     # none|odd|even (maps to modbus_client -p*)
STOPBITS="${STOPBITS:-2}"    # 1|2 (modbus_client -s*)

if [[ -z "${BUS_ARG}" || -z "${ADDR}" ]]; then
  cat <<'USAGE'
Usage:
  get_modbus_device_info.sh <bus|dev> <addr> [baud]

Examples:
  ./get_modbus_device_info.sh 1 12
  ./get_modbus_device_info.sh /dev/ttyRS485-2 42 115200
  PARITY=none STOPBITS=2 ./get_modbus_device_info.sh 1 1 9600

Notes:
  - bus can be: 1|2|m1|m2 or a full device path
  - For registers meaning, see: references/common-modbus-registers.md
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
  modbus_client -mrtu -p"${PARITY}" -s"${STOPBITS}" "${BUS}" -b"${BAUD}" -a"${a}" -t0x03 -r"${r}" -c"${c}" \
    | awk -F'Data:' '/Data:/ {gsub(/[[:space:]]/,"",$2); print $2}'
}

# Convert "0xNNNN 0xNNNN ..." (big-endian u16 words) to a printable string.
modbus_text_from_hex_words() {
  # 0x0000 -> space, strip 0x, swap bytes in each word.
  # shellcheck disable=SC2001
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

modbus_hex() {
  echo "$(modbus_read "$1" "$2" "$3")" | sed 's/0x//g'
}

modbus_u32() {
  local hex
  hex="$(modbus_hex "$1" "$2" "$3" | tr -d ' ')"
  [[ -z "${hex}" ]] && return 1
  echo "$((16#${hex}))"
}

BVER_RAW="$(modbus_read "${ADDR}" 330 8 || true)"
if [[ -z "${BVER_RAW}" ]]; then
  echo "Device ${ADDR} no answer on ${BUS} @${BAUD} parity=${PARITY} stopbits=${STOPBITS}"
  exit 1
fi

BTARGET_HEX="$(echo "${BVER_RAW}" | sed 's/.*0x/0x/')"
BTARGET_DEC="$((BTARGET_HEX))"

BVER_STR="$(modbus_text_from_hex_words "${BVER_RAW}")"
BVER="${BVER_STR} 337: ${BTARGET_HEX}"

if (( (BTARGET_DEC & 0x80) != 0 )); then
  BVER="${BVER} [INTERNAL]"
else
  BVER="${BVER} [production]"
fi
TGT="$((BTARGET_DEC & 127))"
BVER="${BVER} target: ${TGT}"

SIG="$(modbus_text "${ADDR}" 290 12 || true)"
MODEL="$(modbus_text "${ADDR}" 200 20 || true)"

if [[ -z "${MODEL}" ]]; then
  echo "Device ${ADDR} in BOOTLOADER (no model at 200..)"
  echo "Boot signature:     ${SIG}"
  echo "Boot version:       ${BVER}"
  exit 0
fi

VERSION="$(modbus_text "${ADDR}" 250 16 || true)"
SERIAL="$(modbus_hex "${ADDR}" 266 2) - $(modbus_hex "${ADDR}" 268 2) - $(modbus_hex "${ADDR}" 270 2)"
SERIAL_DEC="$(modbus_u32 "${ADDR}" 270 2 || true)"
BUILD_TIME="$(modbus_text "${ADDR}" 220 22 || true)"
GIT_INFO="$(modbus_text "${ADDR}" 220 28 || true)"

echo "Device model:       ${MODEL}"
echo "Device S/N:         ${SERIAL}"
echo "Device S/N decimal: ${SERIAL_DEC}"
echo "Firmware version:   ${VERSION}"
echo "GIT info:           ${GIT_INFO}"
echo "Firmware build time:${BUILD_TIME}"
echo "Boot signature:     ${SIG}"
echo "Boot version:       ${BVER}"

UPTIME="$(modbus_u32 "${ADDR}" 104 2 || true)"
VIN_MV="$(modbus_u32 "${ADDR}" 121 1 || true)"
VIN_MIN_MV="$(modbus_u32 "${ADDR}" 122 1 || true)"
MCU_VCC_MV="$(modbus_u32 "${ADDR}" 123 1 || true)"
MCU_TEMP_X10="$(modbus_u32 "${ADDR}" 124 1 || true)"

if command -v bc >/dev/null 2>&1; then
  VIN="$(echo "scale=3; ${VIN_MV:-0} / 1000" | bc)"
  VIN_MIN="$(echo "scale=3; ${VIN_MIN_MV:-0} / 1000" | bc)"
  MCU_VCC="$(echo "scale=3; ${MCU_VCC_MV:-0} / 1000" | bc)"
  MCU_TEMP="$(echo "scale=1; ${MCU_TEMP_X10:-0} / 10" | bc)"
else
  VIN="${VIN_MV}mV"
  VIN_MIN="${VIN_MIN_MV}mV"
  MCU_VCC="${MCU_VCC_MV}mV"
  MCU_TEMP="${MCU_TEMP_X10}x0.1C"
fi

echo "Device uptime:      ${UPTIME} seconds"
echo "V IN voltage:       ${VIN}   min: ${VIN_MIN}"
echo "MCU temp:           ${MCU_TEMP}"
echo "MCU VCC voltage:    ${MCU_VCC}"

