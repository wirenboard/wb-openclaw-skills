# wb-openclaw-skills

Репозиторий со Skills (локальными инструкциями) для AI агентов OpenClaw, работающих на контроллере Wiren Board.

## Про Agent Skills

AI агенты следуют подходу **Agent Skills** - каждый Skill это папка с `SKILL.md` (YAML-метаданные `name`/`description` + Markdown-инструкции), которая может дополнительно содержать скрипты и ресурсы. Агенты обычно используют подход *progressive disclosure* - сначала читают только `name`/`description` для поиска релевантного Skill'а, затем при совпадении задачи загружают полный `SKILL.md`, а во время выполнения при необходимости еще читают и `references/` или запускают `scripts/`.

Подробнее: https://agentskills.io

## Структура

Каждый Skill живёт в своей папке и обязан иметь файл `SKILL.md`:

```text
skills/<skill-name>/SKILL.md
```

Опционально Skill может содержать:

```text
skills/<skill-name>/scripts/      # исполняемые хелперы (bash/python)
skills/<skill-name>/references/   # справочники/шпаргалки (грузить по мере надобности)
skills/<skill-name>/assets/       # шаблоны/ресурсы
```
