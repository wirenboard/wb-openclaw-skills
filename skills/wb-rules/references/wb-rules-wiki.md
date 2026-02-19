# Wb-rules wiki: операционная выжимка

Источники:  
- `https://wiki.wirenboard.com/wiki/Wb-rules`  
- ссылки на актуальные страницы, указанные в wiki:  
  - `https://wirenboard.com/wiki/index.php?title=Rule_Examples/en`  
  - `https://wirenboard.com/wiki/index.php?title=Rule_Examples/ru`  
  - `https://wirenboard.com/wiki/index.php?title=Wiren_Board_Rule_Engine/en`  
  - `https://wirenboard.com/wiki/index.php?title=Wiren_Board_Rule_Engine/ru`  
Проверено: 2026-02-16

## Важный статус страницы

На странице `Wb-rules` есть пометка, что она устарела (last edited: 2023-08-17) и для актуальной информации нужно переходить на новые страницы `Rule_Examples` и `Wiren_Board_Rule_Engine`.

## Базовые операционные факты

- `wb-rules` — движок автоматизации в контроллерах Wiren Board с поддержкой скриптов на JavaScript.
- Файлы пользовательских правил размещаются в `/etc/wb-rules/`.
- После изменения скриптов состояние выполнения проверяют через:
  - `journalctl -u wb-rules`
- Активная копия загруженных скриптов располагается в `/var/run/wb-rules/`.
- При проблемах с пользовательскими скриптами есть fallback-скрипт:
  - `/usr/share/wb-rules-system/scripts/main.js`

## Рекомендуемый порядок чтения документации

1. Брать операционные ориентиры и пути из этой выжимки.
2. Для синтаксиса и API правил читать `references/wb-rules-readme-guide.md`.
3. Для примеров автоматизаций использовать `Rule_Examples` (RU/EN).
4. Для поведения движка и runtime-деталей использовать `Wiren_Board_Rule_Engine` (RU/EN).

## Практическое применение в ответах

- Если вопрос про "где лежат скрипты" или "почему правило не выполняется", сначала дать пути и команду `journalctl`.
- Если вопрос про "как написать правило", сразу переходить к API и шаблонам из README-выжимки.
- Если нужно объяснение "что сейчас официально", явно отмечать, что старая wiki-страница служит точкой входа и содержит ссылки на актуальные разделы.
