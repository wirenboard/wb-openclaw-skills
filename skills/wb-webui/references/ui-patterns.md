# Универсальные UI-паттерны для WB WebUI

## Цель

Строить интерфейс из runtime-модели контролов, собранной из MQTT state + metadata, а не из жестко прошитого списка полей.

## Минимальная runtime-модель

Для каждого контрола хранить:
- `id`
- `value`
- `type`
- `title`
- `readonly`
- `units`
- `min`
- `max`
- `order`
- `error`

## Mapping `meta/type -> widget`

- `switch` -> checkbox/toggle; писать `1/0` в `/on`.
- `wo-switch` -> button/toggle без чтения state; явно помечать write-only.
- `pushbutton` -> button; отправлять `1` при клике.
- `range` -> slider + число; учитывать `min/max`.
- `text` -> text input + submit button.
- `rgb` -> color picker или 3 канала (если устройство публикует раздельно).
- `value` и другие числовые read-only типы -> value card.
- Неизвестный тип -> read-only fallback (показать raw value и id контрола).

## Поведение записи

- Писать только в `/on`.
- После записи ждать ACK по state-топику с таймаутом.
- Если пришел `meta/error`, показывать ошибку пользователю.
- Для частых изменений (`range`) использовать debounce/throttle при публикации.

## Безопасный рендер

- Не вставлять MQTT payload/metadata в `innerHTML` без экранирования.
- Предпочитать DOM API: `createElement`, `textContent`, `setAttribute`.
- Не строить MQTT topics напрямую из пользовательского свободного ввода.

## UX-практика

- Отображать `online/offline` статус MQTT-клиента.
- Блокировать writable-элементы при `readonly=true`.
- Сортировать контролы по `order`, затем по id.
- Показывать единицы измерения (`units`) рядом со значением.
- Для критичных команд добавлять явное подтверждение.

## Стабильность интерактивных контролов при частых MQTT-апдейтах

- Не делать «full rerender» всей страницы на каждое сообщение.
- Держать стабильные DOM-узлы для writable-контролов (switch/button/input), обновлять только их `state/disabled/class`.
- Для noisy read-only телеметрии (например, звук/движение/частота) применять batch-рендер (`requestAnimationFrame`) или throttle.
- На запись ставить контрол в `pending`, разблокировать только после ACK по state-топику или по `meta/error`/таймауту.
- При таймауте ACK показывать пользователю явный статус (`timeout`), а не молча возвращать кнопку в исходное состояние.
