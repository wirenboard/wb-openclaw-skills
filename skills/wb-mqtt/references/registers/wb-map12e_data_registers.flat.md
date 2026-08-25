# https://wiki.wirenboard.com/wiki/WB-MAP12E_Data_Registers

## Общая информация

Детальное описание погрешностей: Счетчики WB-MAP: измеряемые параметры и погрешности, их названия в веб-интерфейсе Wiren Board.

### Обозначения в шаблонах

В таблицах регистров, описывающих измеряемые величины, используются следующие обозначения.

Для энергий (AP, AN, RP, RN, S, NP, NN): первая буква (A, R, S, N) — тип энергии, второй — направление:

- A — активная;
- R — реактивная;
- S — кажущаяся, вычисляется как U RMS * I RMS;
- N — неактивная.

Направление:

- P — прямая (positive);
- N — обратная (negative).

В таблице описания регистров термин «Суммарная/суммарный» означает, что параметр вычисляется для всех трех фаз трехфазного канала. В случае с расхождением данных в таблице с шаблоном устройства, верным значением регистра считайте соответствующее значение из шаблона. Текущие версии шаблонов находятся по этой ссылке.

#### Примечания к названиям таблиц регистров

Таблицы регистров соответствуют шаблонам для счетчиков.

Здесь $mbusaddr — Modbus-адрес счетчика.

#### Порядок байт, широкие регистры, вычисление значения

Некоторые измеряемые счётчиками значения занимают больше 16 бит — размера одного регистра Modbus. Такие значения записываются в нескольких расположенных подряд регистрах: 32-битные в двух регистрах, а 64-битные — в четырёх. Некоторое стороннее ПО, например, ioBroker, воспринимают Signed 32 little endian, как signed 32 big endian word swap. Если у вас не сходятся расчётные результаты с показаниям в вашем софте — смените там тип.

В таблицах ниже для таких регистров указаны типы u32, u64 (без знака), s32 и s64 (со знаком). В качестве адреса в таблице указан адрес первого из идущих подряд регистров.

Порядок регистров при декодировании может быть прямым (big-endian) и обратным (little-endian). При этом порядок двух байт внутри одного 16-битного регистра всегда прямой, в соответствии со стандартом.

Пример: считываем четыре регистра 0x2200 – 0x2203:

| Номер регистра | 0x2200 | 0x2201 | 0x2202 | 0x2203 |
| --- | --- | --- | --- | --- |
| Содержимое регистра | 0хb4df | 0x0dff | 0x0000 | 0x0000 |
Смотрим в таблицу регистров:

### Условные обозначения

| key | value |
| --- | --- |
| RO / RW | Read only / Read/Write |
| Выделено жирным | Значение регистра по умолчанию |
| xN | Множитель, на который надо умножить число из регистра, чтобы получить значение в единицах измерения. Не указан — считать равным 1 |
| ⚡ | Регистр поддерживает отправку данных с помощью событий Быстрого Modbus. |
| FW | Версия прошивки устройства, с которой появился регистр. Пусто — регистр был всегда. |
| Error: | Значение при ошибке |
| Серый цвет ячейки | Служебный регистр: назначение, формат и содержимое может измениться в новых версиях прошивки |
### Modbus-регистры устройства

| Адрес / Dec | Адрес / Hex | Параметры регистра / Тип | Параметры регистра / Доступ | Параметры регистра / Формат | Описание | Значения | FW |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 8704 | 0x2200 | Input | RO | u64 | Ch 2 Total AP energy | х10 -5, кВт·ч | 2.1 |
Порядок регистров little-endian — значит, регистры идут от младшего к старшему. Поэтому регистры объединяются в шестнадцатеричное число 0x0000 0000 0dff b4df, оно же 234861791 в десятичной системе счисления. Для вычисления энергии нужно умножить его на число в столбце "Значения" (10 -5 = 0.00001), поэтому в итоге получаем 2348.61791 кВт·ч.

Другими словами, чтобы получить итоговое число:

Суммируем результаты: 46303 + 234815488 + 0 + 0 = 234861791. Сумму умножаем на 0.00001 (переносим запятую на 5 знаков влево).

## Таблица Modbus-регистров

### Modbus-регистры устройства

| Адрес / Dec | Адрес / Hex | Параметры регистра / Тип | Параметры регистра / Доступ | Параметры регистра / Формат | Описание | Значения | FW |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5136 | 0x1410 | Input ⚡ | RO | u16 | Urms L1 | х0.01, В | 2.1 |
| 5136 | 0x1410 | Input ⚡ | RO | u32 | Urms L1 | х1.52588*10 -7, В | 2.1 |
| 6144 | 0x1800 | Input | RO | s32 | Upeak L1 inst | х0.01, В | 2.1.0 |
| 6160 | 0x1810 | Input | RO | s32 | Upeak L1 | х0.01, В | 2.1 |
| 5138 | 0x1412 | Input ⚡ | RO | u16 | Urms L2 | х0.01, В | 2.1 |
| 5138 | 0x1412 | Input ⚡ | RO | u32 | Urms L2 | х1.52588*10 -7, В | 2.1 |
| 6146 | 0x1802 | Input | RO | s32 | Upeak L2 inst | х0.01, В | 2.1.0 |
| 6162 | 0x1812 | Input | RO | s32 | Upeak L2 | х0.01, В | 2.1 |
| 5140 | 0x1414 | Input ⚡ | RO | u16 | Urms L3 | х0.01, В | 2.1 |
| 5140 | 0x1414 | Input ⚡ | RO | u32 | Urms L3 | х1.52588*10 -7, В | 2.1 |
| 6148 | 0x1804 | Input | RO | s32 | Upeak L3 inst | х0.01, В | 2.1.0 |
| 6164 | 0x1814 | Input | RO | s32 | Upeak L3 | х0.01, В | 2.1 |
| 5148 | 0x141C | Input | RO | u16 | U L1-L2 | х0.01, В | 2.5.0 |
| 5149 | 0x141D | Input | RO | u16 | U L2-L3 | х0.01, В | 2.5.0 |
| 5150 | 0x141E | Input | RO | u16 | U L3-L1 | х0.01, В | 2.5.0 |
| 4344 | 0x10F8 | Input | RO | u16 | Frequency | х0.01, Гц | 2.1 |
| 4349 | 0x10FD | Input | RO | s16 | Voltage angle L1 | х0.1, ° | 2.1 |
| 4350 | 0x10FE | Input | RO | s16 | Voltage angle L2 | х0.1, ° | 2.1 |
| 4351 | 0x10FF | Input | RO | s16 | Voltage angle L3 | х0.1, ° | 2.1 |
| 5142 | 0x1416 | Input | RO | u16 | Ch 1 Irms L1 | х0.016, А | 2.1 |
| 5142 | 0x1416 | Input | RO | u32 | Ch 1 Irms L1 | х2.44141*10 -7, А | 2.1 |
| 6152 | 0x1808 | Input | RO | s32 | Ch 1 Ipeak L1 inst | х0.016, А | 2.1.0 |
| 6168 | 0x1818 | Input | RO | s32 | Ch 1 Ipeak L1 | х0.016, А | 2.1 |
| 4866 | 0x1302 | Input | RO | s32 | Ch 1 P L1 | х0.00512, Вт | 2.1 |
| 4874 | 0x130A | Input | RO | s32 | Ch 1 Q L1 | х0.00512, вар | 2.1 |
| 4882 | 0x1312 | Input | RO | s32 | Ch 1 S L1 | х0.00512, В·А | 2.1 |
| 5506 | 0x1582 | Input | RO | s32 | Ch 1 N L1 | х0.00512, вар | 2.1 |
| 4285 | 0x10BD | Input | RO | s16 | Ch 1 PF L1 | х0.001 | 2.1 |
| 4612 | 0x1204 | Input | RO | u64 | Ch 1 AP energy L1 | х10 -5, кВт·ч | 2.1 |
| 4628 | 0x1214 | Input | RO | u64 | Ch 1 AN energy L1 | х10 -5, кВт·ч | 2.1 |
| 4644 | 0x1224 | Input | RO | u64 | Ch 1 RP energy L1 | х10 -5, квар·ч | 2.1 |
| 4660 | 0x1234 | Input | RO | u64 | Ch 1 RN energy L1 | х10 -5, квар·ч | 2.1 |
| 6660 | 0x1A04 | Input | RO | u64 | Ch 1 AP energy L1 | х10 -5, кВт·ч | 2.9.0 |
| 6676 | 0x1A14 | Input | RO | u64 | Ch 1 AN energy L1 | х10 -5, кВт·ч | 2.9.0 |
| 6692 | 0x1A24 | Input | RO | u64 | Ch 1 RP energy L1 | х10 -5, квар·ч | 2.9.0 |
| 6708 | 0x1A34 | Input | RO | u64 | Ch 1 RN energy L1 | х10 -5, квар·ч | 2.9.0 |
| 5380 | 0x1504 | Input | RO | u64 | Ch 1 NP energy L1 | х1.422222*10 -9, квар·ч | 2.1 |
| 5396 | 0x1514 | Input | RO | u64 | Ch 1 NN energy L1 | х1.422222*10 -9, квар·ч | 2.1 |
| 5144 | 0x1418 | Input | RO | u16 | Ch 1 Irms L2 | х0.016, А | 2.1 |
| 5144 | 0x1418 | Input | RO | u32 | Ch 1 Irms L2 | х2.44141*10 -7, А | 2.1 |
| 6154 | 0x180A | Input | RO | s32 | Ch 1 Ipeak L2 inst | х0.016, А | 2.1.0 |
| 6170 | 0x181A | Input | RO | s32 | Ch 1 Ipeak L2 | х0.016, А | 2.1 |
| 4868 | 0x1304 | Input | RO | s32 | Ch 1 P L2 | х0.00512, Вт | 2.1 |
| 4876 | 0x130C | Input | RO | s32 | Ch 1 Q L2 | х0.00512, вар | 2.1 |
| 4884 | 0x1314 | Input | RO | s32 | Ch 1 S L2 | х0.00512, В·А | 2.1 |
| 5508 | 0x1584 | Input | RO | s32 | Ch 1 N L2 | х0.00512, вар | 2.1 |
| 4286 | 0x10BE | Input | RO | s16 | Ch 1 PF L2 | х0.001 | 2.1 |
| 4616 | 0x1208 | Input | RO | u64 | Ch 1 AP energy L2 | х10 -5, кВт·ч | 2.1 |
| 4632 | 0x1218 | Input | RO | u64 | Ch 1 AN energy L2 | х10 -5, кВт·ч | 2.1 |
| 4648 | 0x1228 | Input | RO | u64 | Ch 1 RP energy L2 | х10 -5, квар·ч | 2.1 |
| 4664 | 0x1238 | Input | RO | u64 | Ch 1 RN energy L2 | х10 -5, квар·ч | 2.1 |
| 6664 | 0x1A08 | Input | RO | u64 | Ch 1 AP energy L2 | х10 -5, кВт·ч | 2.9.0 |
| 6680 | 0x1A18 | Input | RO | u64 | Ch 1 AN energy L2 | х10 -5, кВт·ч | 2.9.0 |
| 6696 | 0x1A28 | Input | RO | u64 | Ch 1 RP energy L2 | х10 -5, квар·ч | 2.9.0 |
| 6712 | 0x1A38 | Input | RO | u64 | Ch 1 RN energy L2 | х10 -5, квар·ч | 2.9.0 |
| 5384 | 0x1508 | Input | RO | u64 | Ch 1 NP energy L2 | х1.422222*10 -9, квар·ч | 2.1 |
| 5400 | 0x1518 | Input | RO | u64 | Ch 1 NN energy L2 | х1.422222*10 -9, квар·ч | 2.1 |
| 5146 | 0x141A | Input | RO | u16 | Ch 1 Irms L3 | х0.016, А | 2.1 |
| 5146 | 0x141A | Input | RO | u32 | Ch 1 Irms L3 | х2.44141*10 -7, А | 2.1 |
| 6156 | 0x180C | Input | RO | s32 | Ch 1 Ipeak L3 inst | х0.016, А | 2.1.0 |
| 6172 | 0x181C | Input | RO | s32 | Ch 1 Ipeak L3 | х0.016, А | 2.1 |
| 4870 | 0x1306 | Input | RO | s32 | Ch 1 P L3 | х0.00512, Вт | 2.1 |
| 4878 | 0x130E | Input | RO | s32 | Ch 1 Q L3 | х0.00512, вар | 2.1 |
| 4886 | 0x1316 | Input | RO | s32 | Ch 1 S L3 | х0.00512, В·А | 2.1 |
| 5510 | 0x1586 | Input | RO | s32 | Ch 1 N L3 | х0.00512, вар | 2.1 |
| 4287 | 0x10BF | Input | RO | s16 | Ch 1 PF L3 | х0.001 | 2.1 |
| 4620 | 0x120C | Input | RO | u64 | Ch 1 AP energy L3 | х10 -5, кВт·ч | 2.1 |
| 4636 | 0x121C | Input | RO | u64 | Ch 1 AN energy L3 | х10 -5, кВт·ч | 2.1 |
| 4652 | 0x122C | Input | RO | u64 | Ch 1 RP energy L3 | х10 -5, квар·ч | 2.1 |
| 4668 | 0x123C | Input | RO | u64 | Ch 1 RN energy L3 | х10 -5, квар·ч | 2.1 |
| 6668 | 0x1A0C | Input | RO | u64 | Ch 1 AP energy L3 | х10 -5, кВт·ч | 2.9.0 |
| 6684 | 0x1A1C | Input | RO | u64 | Ch 1 AN energy L3 | х10 -5, кВт·ч | 2.9.0 |
| 6700 | 0x1A2C | Input | RO | u64 | Ch 1 RP energy L3 | х10 -5, квар·ч | 2.9.0 |
| 6716 | 0x1A3C | Input | RO | u64 | Ch 1 RN energy L3 | х10 -5, квар·ч | 2.9.0 |
| 5388 | 0x150C | Input | RO | u64 | Ch 1 NP energy L3 | х1.422222*10 -9, квар·ч | 2.1 |
| 5404 | 0x151C | Input | RO | u64 | Ch 1 NN energy L3 | х1.422222*10 -9, квар·ч | 2.1 |
| 4864 | 0x1300 | Input | RO | s32 | Ch 1 Total P | х0.00512, Вт | 2.1 |
| 4872 | 0x1308 | Input | RO | s32 | Ch 1 Total Q | х0.00512, вар | 2.1 |
| 4880 | 0x1310 | Input | RO | s32 | Ch 1 Total S | х0.00512, В·А | 2.1 |
| 5504 | 0x1580 | Input | RO | s32 | Ch 1 Total N | х0.00512, вар | 2.1 |
| 4284 | 0x10BC | Input | RO | s16 | Ch 1 Total PF | 0.001 | 2.1 |
| 4608 | 0x1200 | Input | RO | u64 | Ch 1 Total AP energy | х10 -5, кВт·ч | 2.1 |
| 4624 | 0x1210 | Input | RO | u64 | Ch 1 Total AN energy | х10 -5, кВт·ч | 2.1 |
| 4640 | 0x1220 | Input | RO | u64 | Ch 1 Total RP energy | х10 -5, квар·ч | 2.1 |
| 4656 | 0x1230 | Input | RO | u64 | Ch 1 Total RN energy | х10 -5, квар·ч | 2.1 |
| 6656 | 0x1A00 | Input | RO | u64 | Ch 1 Total AP energy | х10 -5, кВт·ч | 2.9.0 |
| 6672 | 0x1A10 | Input | RO | u64 | Ch 1 Total AN energy | х10 -5, кВт·ч | 2.9.0 |
| 6688 | 0x1A20 | Input | RO | u64 | Ch 1 Total RP energy | х10 -5, квар·ч | 2.9.0 |
| 6704 | 0x1A30 | Input | RO | u64 | Ch 1 Total RN energy | х10 -5, квар·ч | 2.9.0 |
| 5376 | 0x1500 | Input | RO | u64 | Ch 1 Total NP energy | х1.422222*10 -9, квар·ч | 2.1 |
| 5392 | 0x1510 | Input | RO | u64 | Ch 1 Total NN energy | х1.422222*10 -9, квар·ч | 2.1 |
| 4345 | 0x10F9 | Input | RO | s16 | Ch 1 Phase angle L1 | х0.1, ° | 2.1 |
| 4346 | 0x10FA | Input | RO | s16 | Ch 1 Phase angle L2 | х0.1, ° | 2.1 |
| 4347 | 0x10FB | Input | RO | s16 | Ch 1 Phase angle L3 | х0.1, ° | 2.1 |
| 9238 | 0x2416 | Input | RO | u16 | Ch 2 Irms L1 | х0.016, А | 2.1 |
| 9238 | 0x2416 | Input | RO | u32 | Ch 2 Irms L1 | х2.44141*10 -7, А | 2.1 |
| 10248 | 0x2808 | Input | RO | s32 | Ch 2 Ipeak L1 inst | х0.016, А | 2.1.0 |
| 10264 | 0x2818 | Input | RO | s32 | Ch 2 Ipeak L1 | х0.016, А | 2.1 |
| 8962 | 0x2302 | Input | RO | s32 | Ch 2 P L1 | х0.00512, Вт | 2.1 |
| 8970 | 0x230A | Input | RO | s32 | Ch 2 Q L1 | х0.00512, вар | 2.1 |
| 8978 | 0x2312 | Input | RO | s32 | Ch 2 S L1 | х0.00512, В·А | 2.1 |
| 9602 | 0x2582 | Input | RO | s32 | Ch 2 N L1 | х0.00512, вар | 2.1 |
| 8381 | 0x20BD | Input | RO | s16 | Ch 2 PF L1 | х0.001 | 2.1 |
| 8708 | 0x2204 | Input | RO | u64 | Ch 2 AP energy L1 | х10 -5, кВт·ч | 2.1 |
| 8724 | 0x2214 | Input | RO | u64 | Ch 2 AN energy L1 | х10 -5, кВт·ч | 2.1 |
| 8740 | 0x2224 | Input | RO | u64 | Ch 2 RP energy L1 | х10 -5, квар·ч | 2.1 |
| 8756 | 0x2234 | Input | RO | u64 | Ch 2 RN energy L1 | х10 -5, квар·ч | 2.1 |
| 10756 | 0x2A04 | Input | RO | u64 | Ch 2 AP energy L1 | х10 -5, кВт·ч | 2.9.0 |
| 10772 | 0x2A14 | Input | RO | u64 | Ch 2 AN energy L1 | х10 -5, кВт·ч | 2.9.0 |
| 10788 | 0x2A24 | Input | RO | u64 | Ch 2 RP energy L1 | х10 -5, квар·ч | 2.9.0 |
| 10804 | 0x2A34 | Input | RO | u64 | Ch 2 RN energy L1 | х10 -5, квар·ч | 2.9.0 |
| 9476 | 0x2504 | Input | RO | u64 | Ch 2 NP energy L1 | х1.422222*10 -9, квар·ч | 2.1 |
| 9492 | 0x2514 | Input | RO | u64 | Ch 2 NN energy L1 | х1.422222*10 -9, квар·ч | 2.1 |
| 9240 | 0x2418 | Input | RO | u16 | Ch 2 Irms L2 | х0.016, А | 2.1 |
| 9240 | 0x2418 | Input | RO | u32 | Ch 2 Irms L2 | х2.44141*10 -7, А | 2.1 |
| 10250 | 0x280A | Input | RO | s32 | Ch 2 Ipeak L2 inst | х0.016, А | 2.1.0 |
| 10266 | 0x281A | Input | RO | s32 | Ch 2 Ipeak L2 | х0.016, А | 2.1 |
| 8964 | 0x2304 | Input | RO | s32 | Ch 2 P L2 | х0.00512, Вт | 2.1 |
| 8972 | 0x230C | Input | RO | s32 | Ch 2 Q L2 | х0.00512, вар | 2.1 |
| 8980 | 0x2314 | Input | RO | s32 | Ch 2 S L2 | х0.00512, В·А | 2.1 |
| 9604 | 0x2584 | Input | RO | s32 | Ch 2 N L2 | х0.00512, вар | 2.1 |
| 8382 | 0x20BE | Input | RO | s16 | Ch 2 PF L2 | х0.001 | 2.1 |
| 8712 | 0x2208 | Input | RO | u64 | Ch 2 AP energy L2 | х10 -5, кВт·ч | 2.1 |
| 8728 | 0x2218 | Input | RO | u64 | Ch 2 AN energy L2 | х10 -5, кВт·ч | 2.1 |
| 8744 | 0x2228 | Input | RO | u64 | Ch 2 RP energy L2 | х10 -5, квар·ч | 2.1 |
| 8760 | 0x2238 | Input | RO | u64 | Ch 2 RN energy L2 | х10 -5, квар·ч | 2.1 |
| 10760 | 0x2A08 | Input | RO | u64 | Ch 2 AP energy L2 | х10 -5, кВт·ч | 2.9.0 |
| 10776 | 0x2A18 | Input | RO | u64 | Ch 2 AN energy L2 | х10 -5, кВт·ч | 2.9.0 |
| 10792 | 0x2A28 | Input | RO | u64 | Ch 2 RP energy L2 | х10 -5, квар·ч | 2.9.0 |
| 10808 | 0x2A38 | Input | RO | u64 | Ch 2 RN energy L2 | х10 -5, квар·ч | 2.9.0 |
| 9480 | 0x2508 | Input | RO | u64 | Ch 2 NP energy L2 | х1.422222*10 -9, квар·ч | 2.1 |
| 9496 | 0x2518 | Input | RO | u64 | Ch 2 NN energy L2 | х1.422222*10 -9, квар·ч | 2.1 |
| 9242 | 0x241A | Input | RO | u16 | Ch 2 Irms L3 | х0.016, А | 2.1 |
| 9242 | 0x241A | Input | RO | u32 | Ch 2 Irms L3 | х2.44141*10 -7, А | 2.1 |
| 10252 | 0x280C | Input | RO | s32 | Ch 2 Ipeak L3 inst | х0.016, А | 2.1.0 |
| 10268 | 0x281C | Input | RO | s32 | Ch 2 Ipeak L3 | х0.016, А | 2.1 |
| 8966 | 0x2306 | Input | RO | s32 | Ch 2 P L3 | х0.00512, Вт | 2.1 |
| 8974 | 0x230E | Input | RO | s32 | Ch 2 Q L3 | х0.00512, вар | 2.1 |
| 8982 | 0x2316 | Input | RO | s32 | Ch 2 S L3 | х0.00512, В·А | 2.1 |
| 9606 | 0x2586 | Input | RO | s32 | Ch 2 N L3 | х0.00512, вар | 2.1 |
| 8383 | 0x20BF | Input | RO | s16 | Ch 2 PF L3 | х0.001 | 2.1 |
| 8716 | 0x220C | Input | RO | u64 | Ch 2 AP energy L3 | х10 -5, кВт·ч | 2.1 |
| 8732 | 0x221C | Input | RO | u64 | Ch 2 AN energy L3 | х10 -5, кВт·ч | 2.1 |
| 8748 | 0x222C | Input | RO | u64 | Ch 2 RP energy L3 | х10 -5, квар·ч | 2.1 |
| 8764 | 0x223C | Input | RO | u64 | Ch 2 RN energy L3 | х10 -5, квар·ч | 2.1 |
| 10764 | 0x2A0C | Input | RO | u64 | Ch 2 AP energy L3 | х10 -5, кВт·ч | 2.9.0 |
| 10780 | 0x2A1C | Input | RO | u64 | Ch 2 AN energy L3 | х10 -5, кВт·ч | 2.9.0 |
| 10796 | 0x2A2C | Input | RO | u64 | Ch 2 RP energy L3 | х10 -5, квар·ч | 2.9.0 |
| 10812 | 0x2A3C | Input | RO | u64 | Ch 2 RN energy L3 | х10 -5, квар·ч | 2.9.0 |
| 9484 | 0x250C | Input | RO | u64 | Ch 2 NP energy L3 | х1.422222*10 -9, квар·ч | 2.1 |
| 9500 | 0x251C | Input | RO | u64 | Ch 2 NN energy L3 | х1.422222*10 -9, квар·ч | 2.1 |
| 8960 | 0x2300 | Input | RO | s32 | Ch 2 Total P | х0.00512, Вт | 2.1 |
| 8968 | 0x2308 | Input | RO | s32 | Ch 2 Total Q | х0.00512, вар | 2.1 |
| 8976 | 0x2310 | Input | RO | s32 | Ch 2 Total S | х0.00512, В·А | 2.1 |
| 9600 | 0x2580 | Input | RO | s32 | Ch 2 Total N | х0.00512, вар | 2.1 |
| 8380 | 0x20BC | Input | RO | s16 | Ch 2 Total PF | x0.001 | 2.1 |
| 8704 | 0x2200 | Input | RO | u64 | Ch 2 Total AP energy | х10 -5, кВт·ч | 2.1 |
| 8720 | 0x2210 | Input | RO | u64 | Ch 2 Total AN energy | х10 -5, кВт·ч | 2.1 |
| 8736 | 0x2220 | Input | RO | u64 | Ch 2 Total RP energy | х10 -5, квар·ч | 2.1 |
| 8752 | 0x2230 | Input | RO | u64 | Ch 2 Total RN energy | х10 -5, квар·ч | 2.1 |
| 10752 | 0x2A00 | Input | RO | u64 | Ch 2 Total AP energy | х10 -5, кВт·ч | 2.9.0 |
| 10768 | 0x2A10 | Input | RO | u64 | Ch 2 Total AN energy | х10 -5, кВт·ч | 2.9.0 |
| 10784 | 0x2A20 | Input | RO | u64 | Ch 2 Total RP energy | х10 -5, квар·ч | 2.9.0 |
| 10800 | 0x2A30 | Input | RO | u64 | Ch 2 Total RN energy | х10 -5, квар·ч | 2.9.0 |
| 9472 | 0x2500 | Input | RO | u64 | Ch 2 Total NP energy | х1.422222*10 -9, квар·ч | 2.1 |
| 9488 | 0x2510 | Input | RO | u64 | Ch 2 Total NN energy | х1.422222*10 -9, квар·ч | 2.1 |
| 8441 | 0x20F9 | Input | RO | s16 | Ch 2 Phase angle L1 | х0.1, ° | 2.1 |
| 8442 | 0x20FA | Input | RO | s16 | Ch 2 Phase angle L2 | х0.1, ° | 2.1 |
| 8443 | 0x20FB | Input | RO | s16 | Ch 2 Phase angle L3 | х0.1, ° | 2.1 |
| 13334 | 0x3416 | Input | RO | u16 | Ch 3 Irms L1 | х0.016, А | 2.1 |
| 13334 | 0x3416 | Input | RO | u32 | Ch 3 Irms L1 | х2.44141*10 -7, А | 2.1 |
| 14344 | 0x3808 | Input | RO | s32 | Ch 3 Ipeak L1 inst | х0.016, А | 2.1.0 |
| 14360 | 0x3818 | Input | RO | s32 | Ch 3 Ipeak L1 | х0.016, А | 2.1 |
| 13058 | 0x3302 | Input | RO | s32 | Ch 3 P L1 | х0.00512, Вт | 2.1 |
| 13066 | 0x330A | Input | RO | s32 | Ch 3 Q L1 | х0.00512, вар | 2.1 |
| 13074 | 0x3312 | Input | RO | s32 | Ch 3 S L1 | х0.00512, В·А | 2.1 |
| 13698 | 0x3582 | Input | RO | s32 | Ch 3 N L1 | х0.00512, вар | 2.1 |
| 12477 | 0x30BD | Input | RO | s16 | Ch 3 PF L1 | х0.001 | 2.1 |
| 12804 | 0x3204 | Input | RO | u64 | Ch 3 AP energy L1 | х10 -5, кВт·ч | 2.1 |
| 12820 | 0x3214 | Input | RO | u64 | Ch 3 AN energy L1 | х10 -5, кВт·ч | 2.1 |
| 12836 | 0x3224 | Input | RO | u64 | Ch 3 RP energy L1 | х10 -5, квар·ч | 2.1 |
| 12852 | 0x3234 | Input | RO | u64 | Ch 3 RN energy L1 | х10 -5, квар·ч | 2.1 |
| 14852 | 0x3A04 | Input | RO | u64 | Ch 3 AP energy L1 | х10 -5, кВт·ч | 2.9.0 |
| 14868 | 0x3A14 | Input | RO | u64 | Ch 3 AN energy L1 | х10 -5, кВт·ч | 2.9.0 |
| 14884 | 0x3A24 | Input | RO | u64 | Ch 3 RP energy L1 | х10 -5, квар·ч | 2.9.0 |
| 14900 | 0x3A34 | Input | RO | u64 | Ch 3 RN energy L1 | х10 -5, квар·ч | 2.9.0 |
| 13572 | 0x3504 | Input | RO | u64 | Ch 3 NP energy L1 | х1.422222*10 -9, квар·ч | 2.1 |
| 13588 | 0x3514 | Input | RO | u64 | Ch 3 NN energy L1 | х1.422222*10 -9, квар·ч | 2.1 |
| 13336 | 0x3418 | Input | RO | u16 | Ch 3 Irms L2 | х0.016, А | 2.1 |
| 13336 | 0x3418 | Input | RO | u32 | Ch 3 Irms L2 | х2.44141*10 -7, А | 2.1 |
| 14346 | 0x380A | Input | RO | s32 | Ch 3 Ipeak L2 inst | х0.016, А | 2.1.0 |
| 14362 | 0x381A | Input | RO | s32 | Ch 3 Ipeak L2 | х0.016, А | 2.1 |
| 13060 | 0x3304 | Input | RO | s32 | Ch 3 P L2 | х0.00512, Вт | 2.1 |
| 13068 | 0x330C | Input | RO | s32 | Ch 3 Q L2 | х0.00512, вар | 2.1 |
| 13076 | 0x3314 | Input | RO | s32 | Ch 3 S L2 | х0.00512, В·А | 2.1 |
| 13700 | 0x3584 | Input | RO | s32 | Ch 3 N L2 | х0.00512, вар | 2.1 |
| 12478 | 0x30BE | Input | RO | s16 | Ch 3 PF L2 | х0.001 | 2.1 |
| 12808 | 0x3208 | Input | RO | u64 | Ch 3 AP energy L2 | х10 -5, кВт·ч | 2.1 |
| 12824 | 0x3218 | Input | RO | u64 | Ch 3 AN energy L2 | х10 -5, кВт·ч | 2.1 |
| 12840 | 0x3228 | Input | RO | u64 | Ch 3 RP energy L2 | х10 -5, квар·ч | 2.1 |
| 12856 | 0x3238 | Input | RO | u64 | Ch 3 RN energy L2 | х10 -5, квар·ч | 2.1 |
| 14856 | 0x3A08 | Input | RO | u64 | Ch 3 AP energy L2 | х10 -5, кВт·ч | 2.9.0 |
| 14872 | 0x3A18 | Input | RO | u64 | Ch 3 AN energy L2 | х10 -5, кВт·ч | 2.9.0 |
| 14888 | 0x3A28 | Input | RO | u64 | Ch 3 RP energy L2 | х10 -5, квар·ч | 2.9.0 |
| 14904 | 0x3A38 | Input | RO | u64 | Ch 3 RN energy L2 | х10 -5, квар·ч | 2.9.0 |
| 13576 | 0x3508 | Input | RO | u64 | Ch 3 NP energy L2 | х1.422222*10 -9, квар·ч | 2.1 |
| 13592 | 0x3518 | Input | RO | u64 | Ch 3 NN energy L2 | х1.422222*10 -9, квар·ч | 2.1 |
| 13338 | 0x341A | Input | RO | u16 | Ch 3 Irms L3 | х0.016, А | 2.1 |
| 13338 | 0x341A | Input | RO | u32 | Ch 3 Irms L3 | х2.44141*10 -7, А | 2.1 |
| 14348 | 0x380C | Input | RO | s32 | Ch 3 Ipeak L3 inst | х0.016, А | 2.1.0 |
| 14364 | 0x381C | Input | RO | s32 | Ch 3 Ipeak L3 | х0.016, А | 2.1 |
| 13062 | 0x3306 | Input | RO | s32 | Ch 3 P L3 | х0.00512, Вт | 2.1 |
| 13070 | 0x330E | Input | RO | s32 | Ch 3 Q L3 | х0.00512, вар | 2.1 |
| 13078 | 0x3316 | Input | RO | s32 | Ch 3 S L3 | х0.00512, В·А | 2.1 |
| 13702 | 0x3586 | Input | RO | s32 | Ch 3 N L3 | х0.00512, вар | 2.1 |
| 12479 | 0x30BF | Input | RO | s16 | Ch 3 PF L3 | х0.001 | 2.1 |
| 12812 | 0x320C | Input | RO | u64 | Ch 3 AP energy L3 | х10 -5, кВт·ч | 2.1 |
| 12828 | 0x321C | Input | RO | u64 | Ch 3 AN energy L3 | х10 -5, кВт·ч | 2.1 |
| 12844 | 0x322C | Input | RO | u64 | Ch 3 RP energy L3 | х10 -5, квар·ч | 2.1 |
| 12860 | 0x323C | Input | RO | u64 | Ch 3 RN energy L3 | х10 -5, квар·ч | 2.1 |
| 14860 | 0x3A0C | Input | RO | u64 | Ch 3 AP energy L3 | х10 -5, кВт·ч | 2.9.0 |
| 14876 | 0x3A1C | Input | RO | u64 | Ch 3 AN energy L3 | х10 -5, кВт·ч | 2.9.0 |
| 14892 | 0x3A2C | Input | RO | u64 | Ch 3 RP energy L3 | х10 -5, квар·ч | 2.9.0 |
| 14908 | 0x3A3C | Input | RO | u64 | Ch 3 RN energy L3 | х10 -5, квар·ч | 2.9.0 |
| 13580 | 0x350C | Input | RO | u64 | Ch 3 NP energy L3 | х1.422222*10 -9, квар·ч | 2.1 |
| 13596 | 0x351C | Input | RO | u64 | Ch 3 NN energy L3 | х1.422222*10 -9, квар·ч | 2.1 |
| 13056 | 0x3300 | Input | RO | s32 | Ch 3 Total P | х0.00512, Вт | 2.1 |
| 13064 | 0x3308 | Input | RO | s32 | Ch 3 Total Q | х0.00512, вар | 2.1 |
| 13072 | 0x3310 | Input | RO | s32 | Ch 3 Total S | х0.00512, В·А | 2.1 |
| 13696 | 0x3580 | Input | RO | s32 | Ch 3 Total N | х0.00512, вар | 2.1 |
| 12476 | 0x30BC | Input | RO | s16 | Ch 3 Total PF | x0.001 | 2.1 |
| 12800 | 0x3200 | Input | RO | u64 | Ch 3 Total AP energy | х10 -5, кВт·ч | 2.1 |
| 12816 | 0x3210 | Input | RO | u64 | Ch 3 Total AN energy | х10 -5, кВт·ч | 2.1 |
| 12832 | 0x3220 | Input | RO | u64 | Ch 3 Total RP energy | х10 -5, квар·ч | 2.1 |
| 12848 | 0x3230 | Input | RO | u64 | Ch 3 Total RN energy | х10 -5, квар·ч | 2.1 |
| 14848 | 0x3A00 | Input | RO | u64 | Ch 3 Total AP energy | х10 -5, кВт·ч | 2.9.0 |
| 14864 | 0x3A10 | Input | RO | u64 | Ch 3 Total AN energy | х10 -5, кВт·ч | 2.9.0 |
| 14880 | 0x3A20 | Input | RO | u64 | Ch 3 Total RP energy | х10 -5, квар·ч | 2.9.0 |
| 14896 | 0x3A30 | Input | RO | u64 | Ch 3 Total RN energy | х10 -5, квар·ч | 2.9.0 |
| 13568 | 0x3500 | Input | RO | u64 | Ch 3 Total NP energy | х1.422222*10 -9, квар·ч | 2.1 |
| 13584 | 0x3510 | Input | RO | u64 | Ch 3 Total NN energy | х1.422222*10 -9, квар·ч | 2.1 |
| 12537 | 0x30F9 | Input | RO | s16 | Ch 3 Phase angle L1 | х0.1, ° | 2.1 |
| 12538 | 0x30FA | Input | RO | s16 | Ch 3 Phase angle L2 | х0.1, ° | 2.1 |
| 12539 | 0x30FB | Input | RO | s16 | Ch 3 Phase angle L3 | х0.1, ° | 2.1 |
| 17430 | 0x4416 | Input | RO | u16 | Ch 4 Irms L1 | х0.016, А | 2.1 |
| 17430 | 0x4416 | Input | RO | u32 | Ch 4 Irms L1 | х2.44141*10 -7, А | 2.1 |
| 18440 | 0x4808 | Input | RO | s32 | Ch 4 Ipeak L1 inst | х0.016, А | 2.1.0 |
| 18456 | 0x4818 | Input | RO | s32 | Ch 4 Ipeak L1 | х0.016, А | 2.1 |
| 17154 | 0x4302 | Input | RO | s32 | Ch 4 P L1 | х0.00512, Вт | 2.1 |
| 17162 | 0x430A | Input | RO | s32 | Ch 4 Q L1 | х0.00512, вар | 2.1 |
| 17170 | 0x4312 | Input | RO | s32 | Ch 4 S L1 | х0.00512, В·А | 2.1 |
| 17794 | 0x4582 | Input | RO | s32 | Ch 4 N L1 | х0.00512, вар | 2.1 |
| 16573 | 0x40BD | Input | RO | s16 | Ch 4 PF L1 | х0.001 | 2.1 |
| 16900 | 0x4204 | Input | RO | u64 | Ch 4 AP energy L1 | х10 -5, кВт·ч | 2.1 |
| 16916 | 0x4214 | Input | RO | u64 | Ch 4 AN energy L1 | х10 -5, кВт·ч | 2.1 |
| 16932 | 0x4224 | Input | RO | u64 | Ch 4 RP energy L1 | х10 -5, квар·ч | 2.1 |
| 16948 | 0x4234 | Input | RO | u64 | Ch 4 RN energy L1 | х10 -5, квар·ч | 2.1 |
| 18948 | 0x4A04 | Input | RO | u64 | Ch 4 AP energy L1 | х10 -5, кВт·ч | 2.9.0 |
| 18964 | 0x4A14 | Input | RO | u64 | Ch 4 AN energy L1 | х10 -5, кВт·ч | 2.9.0 |
| 18980 | 0x4A24 | Input | RO | u64 | Ch 4 RP energy L1 | х10 -5, квар·ч | 2.9.0 |
| 18996 | 0x4A34 | Input | RO | u64 | Ch 4 RN energy L1 | х10 -5, квар·ч | 2.9.0 |
| 17668 | 0x4504 | Input | RO | u64 | Ch 4 NP energy L1 | х1.422222*10 -9, квар·ч | 2.1 |
| 17684 | 0x4514 | Input | RO | u64 | Ch 4 NN energy L1 | х1.422222*10 -9, квар·ч | 2.1 |
| 17432 | 0x4418 | Input | RO | u16 | Ch 4 Irms L2 | х0.016, А | 2.1 |
| 17432 | 0x4418 | Input | RO | u32 | Ch 4 Irms L2 | х2.44141*10 -7, А | 2.1 |
| 18442 | 0x480A | Input | RO | s32 | Ch 4 Ipeak L2 inst | х0.016, А | 2.1.0 |
| 18458 | 0x481A | Input | RO | s32 | Ch 4 Ipeak L2 | х0.016, А | 2.1 |
| 17156 | 0x4304 | Input | RO | s32 | Ch 4 P L2 | х0.00512, Вт | 2.1 |
| 17164 | 0x430C | Input | RO | s32 | Ch 4 Q L2 | х0.00512, вар | 2.1 |
| 17172 | 0x4314 | Input | RO | s32 | Ch 4 S L2 | х0.00512, В·А | 2.1 |
| 17796 | 0x4584 | Input | RO | s32 | Ch 4 N L2 | х0.00512, вар | 2.1 |
| 16574 | 0x40BE | Input | RO | s16 | Ch 4 PF L2 | х0.001 | 2.1 |
| 16904 | 0x4208 | Input | RO | u64 | Ch 4 AP energy L2 | х10 -5, кВт·ч | 2.1 |
| 16920 | 0x4218 | Input | RO | u64 | Ch 4 AN energy L2 | х10 -5, кВт·ч | 2.1 |
| 16936 | 0x4228 | Input | RO | u64 | Ch 4 RP energy L2 | х10 -5, квар·ч | 2.1 |
| 16952 | 0x4238 | Input | RO | u64 | Ch 4 RN energy L2 | х10 -5, квар·ч | 2.1 |
| 18952 | 0x4A08 | Input | RO | u64 | Ch 4 AP energy L2 | х10 -5, кВт·ч | 2.9.0 |
| 18968 | 0x4A18 | Input | RO | u64 | Ch 4 AN energy L2 | х10 -5, кВт·ч | 2.9.0 |
| 18984 | 0x4A28 | Input | RO | u64 | Ch 4 RP energy L2 | х10 -5, квар·ч | 2.9.0 |
| 19000 | 0x4A38 | Input | RO | u64 | Ch 4 RN energy L2 | х10 -5, квар·ч | 2.9.0 |
| 17672 | 0x4508 | Input | RO | u64 | Ch 4 NP energy L2 | х1.422222*10 -9, квар·ч | 2.1 |
| 17688 | 0x4518 | Input | RO | u64 | Ch 4 NN energy L2 | х1.422222*10 -9, квар·ч | 2.1 |
| 17434 | 0x441A | Input | RO | u16 | Ch 4 Irms L3 | х0.016, А | 2.1 |
| 17434 | 0x441A | Input | RO | u32 | Ch 4 Irms L3 | х2.44141*10 -7, А | 2.1 |
| 18444 | 0x480C | Input | RO | s32 | Ch 4 Ipeak L3 inst | х0.016, А | 2.1.0 |
| 18460 | 0x481C | Input | RO | s32 | Ch 4 Ipeak L3 | х0.016, А | 2.1 |
| 17158 | 0x4306 | Input | RO | s32 | Ch 4 P L3 | х0.00512, Вт | 2.1 |
| 17166 | 0x430E | Input | RO | s32 | Ch 4 Q L3 | х0.00512, вар | 2.1 |
| 17174 | 0x4316 | Input | RO | s32 | Ch 4 S L3 | х0.00512, В·А | 2.1 |
| 17798 | 0x4586 | Input | RO | s32 | Ch 4 N L3 | х0.00512, вар | 2.1 |
| 16575 | 0x40BF | Input | RO | s16 | Ch 4 PF L3 | х0.001 | 2.1 |
| 16908 | 0x420C | Input | RO | u64 | Ch 4 AP energy L3 | х10 -5, кВт·ч | 2.1 |
| 16924 | 0x421C | Input | RO | u64 | Ch 4 AN energy L3 | х10 -5, кВт·ч | 2.1 |
| 16940 | 0x422C | Input | RO | u64 | Ch 4 RP energy L3 | х10 -5, квар·ч | 2.1 |
| 16956 | 0x423C | Input | RO | u64 | Ch 4 RN energy L3 | х10 -5, квар·ч | 2.1 |
| 18956 | 0x4A0C | Input | RO | u64 | Ch 4 AP energy L3 | х10 -5, кВт·ч | 2.9.0 |
| 18972 | 0x4A1C | Input | RO | u64 | Ch 4 AN energy L3 | х10 -5, кВт·ч | 2.9.0 |
| 18988 | 0x4A2C | Input | RO | u64 | Ch 4 RP energy L3 | х10 -5, квар·ч | 2.9.0 |
| 19004 | 0x4A3C | Input | RO | u64 | Ch 4 RN energy L3 | х10 -5, квар·ч | 2.9.0 |
| 17676 | 0x450C | Input | RO | u64 | Ch 4 NP energy L3 | х1.422222*10 -9, квар·ч | 2.1 |
| 17692 | 0x451C | Input | RO | u64 | Ch 4 NN energy L3 | х1.422222*10 -9, квар·ч | 2.1 |
| 17152 | 0x4300 | Input | RO | s32 | Ch 4 Total P | х0.00512, Вт | 2.1 |
| 17160 | 0x4308 | Input | RO | s32 | Ch 4 Total Q | х0.00512, вар | 2.1 |
| 17168 | 0x4310 | Input | RO | s32 | Ch 4 Total S | х0.00512, В·А | 2.1 |
| 17792 | 0x4580 | Input | RO | s32 | Ch 4 Total N | х0.00512, вар | 2.1 |
| 16572 | 0x40BC | Input | RO | s16 | Ch 4 Total PF | x0.001 | 2.1 |
| 16896 | 0x4200 | Input | RO | u64 | Ch 4 Total AP energy | х10 -5, кВт·ч | 2.1 |
| 16912 | 0x4210 | Input | RO | u64 | Ch 4 Total AN energy | х10 -5, кВт·ч | 2.1 |
| 16928 | 0x4220 | Input | RO | u64 | Ch 4 Total RP energy | х10 -5, квар·ч | 2.1 |
| 16944 | 0x4230 | Input | RO | u64 | Ch 4 Total RN energy | х10 -5, квар·ч | 2.1 |
| 18944 | 0x4A00 | Input | RO | u64 | Ch 4 Total AP energy | х10 -5, кВт·ч | 2.9.0 |
| 18960 | 0x4A10 | Input | RO | u64 | Ch 4 Total AN energy | х10 -5, кВт·ч | 2.9.0 |
| 18976 | 0x4A20 | Input | RO | u64 | Ch 4 Total RP energy | х10 -5, квар·ч | 2.9.0 |
| 18992 | 0x4A30 | Input | RO | u64 | Ch 4 Total RN energy | х10 -5, квар·ч | 2.9.0 |
| 17666 | 0x4502 | Input | RO | u64 | Ch 4 Total NP energy | х1.422222*10 -9, квар·ч | 2.1 |
| 17682 | 0x4512 | Input | RO | u64 | Ch 4 Total NN energy | х1.422222*10 -9, квар·ч | 2.1 |
| 16633 | 0x40F9 | Input | RO | s16 | Ch 4 Phase angle L1 | х0.1, ° | 2.1 |
| 16634 | 0x40FA | Input | RO | s16 | Ch 4 Phase angle L2 | х0.1, ° | 2.1 |
| 16635 | 0x40FB | Input | RO | s16 | Ch 4 Phase angle L3 | х0.1, ° | 2.1 |
