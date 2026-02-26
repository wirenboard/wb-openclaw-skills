# Upstream links для WB WebUI

Открывать этот файл, когда нужно подтвердить официальные правила MQTT conventions, размещения конфигов и сетевого доступа.

## Wiren Board Wiki

- Wb-mqtt-serial templates:
  - https://wiki.wirenboard.com/wiki/Wb-mqtt-serial_templates
- Connecting Third Party Devices to Wiren Board:
  - https://wiki.wirenboard.com/wiki/Connecting_Third_Party_Devices_to_Wiren_Board

## GitHub

- WB conventions (topic ids и правила именования):
  - https://github.com/wirenboard/conventions
- wb-mqtt-serial:
  - https://github.com/wirenboard/wb-mqtt-serial

## Что проверять по upstream

- Правильную семантику `state` vs `/on`.
- Формирование `device_id` и MQTT topic ids.
- Ограничения по безопасности и сетевому доступу в конкретной инсталляции.
