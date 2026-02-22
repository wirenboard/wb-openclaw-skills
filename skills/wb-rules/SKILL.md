---
name: wb-rules
description: 'Консультировать по возможностям ПО и web-интерфейса контроллеров Wiren Board и разрабатывать/объяснять/отлаживать скрипты wb-rules на JavaScript. Использовать, когда нужно: (1) понять, какие функции доступны на контроллере и в UI/Cloud, (2) написать или исправить правило wb-rules (when/cron/asSoonAs, virtual devices, timers, modules), (3) диагностировать выполнение правил через логи и системные пути (`/etc/wb-rules`, `/var/run/wb-rules`, `journalctl -u wb-rules`), (4) подготовить практический шаблон автоматизации под Wiren Board, (5) реализовать интеграцию OpenClaw и wb-rules через MQTT и hooks (`/hooks/wake`), (6) настроить быстрые Telegram-уведомления из wb-rules через `POST /tools/invoke` (напрямую или в hybrid-схеме с агентом).'
---

# WB Rules

## Короткий workflow

1. Определить тип запроса:
- возможности контроллера/UI/Cloud;
- разработка или объяснение скрипта wb-rules;
- отладка уже работающих правил.
2. Открыть только нужный reference-файл:
- `references/wb-software-capabilities.md` для возможностей контроллера, web-интерфейса и WB Cloud;
- `references/wb-rules-wiki.md` для операционных деталей (где лежат скрипты, как смотреть логи, какие страницы считать актуальными);
- `references/wb-rules-readme-guide.md` для API и практики написания правил.
- `references/openclaw-wb-rules-integration.md` для двусторонней интеграции OpenClaw и wb-rules (MQTT и hooks).
- `references/wb-rules-telegram-notify.md` для быстрой отправки Telegram-уведомлений из wb-rules без agent turn и для hybrid-сценариев.
3. Сформировать решение в формате "минимально работающий скрипт + шаги проверки".

## Практика разработки правил

- Писать правила с явным триггером (`whenChanged`, `when`, `asSoonAs`, `cron`), чтобы поведение было предсказуемым.
- Для длительных операций использовать таймеры и неблокирующие вызовы (`runShellCommand`), не блокировать обработчик правила.
- При необходимости состояния между перезапусками использовать `PersistentStorage`.
- Для сложных сценариев декомпозировать код на модули и подключать их через `require`.
- Для интерфейсных сценариев создавать `defineVirtualDevice` и управлять controls через `dev[...]`.

## Проверка и отладка

- Проверять синтаксис и запуск правила на контроллере после деплоя.
- Читать журнал `wb-rules`: `journalctl -u wb-rules`.
- Если правило не применяется, проверить файл в `/etc/wb-rules/` и активную копию в `/var/run/wb-rules/`.
- Для спорных мест сверяться с актуальными документами из `references/` и учитывать ограничения синтаксиса (ES6 поддержан не полностью).

## Навигация по references

- `references/wb-software-capabilities.md`: обзор встроенного ПО, web-интерфейса и ключевых функций контроллера.
- `references/wb-rules-wiki.md`: где хранить скрипты, как диагностировать, какие официальные страницы открывать в первую очередь.
- `references/wb-rules-readme-guide.md`: компактный справочник по `defineRule`, `defineVirtualDevice`, таймерам, модулям, persistent storage и ограничениям движка.
- `references/openclaw-wb-rules-integration.md`: минимальная рабочая схема OpenClaw <-> wb-rules, настройка hooks, примеры `curl`/`wb-rules`, throttling и практические ограничения.
- `references/wb-rules-telegram-notify.md`: direct и hybrid отправка Telegram из wb-rules через `POST /tools/invoke`, токены, helper-функции и диагностика.
