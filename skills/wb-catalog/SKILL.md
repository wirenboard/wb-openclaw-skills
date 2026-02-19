---
name: wb-catalog
description: "Функциональный каталог Modbus-устройств Wiren Board с быстрым выбором нужной модели и переходом в подробные страницы по каждому устройству. Используй, когда нужно: (1) определить назначение конкретного устройства WB, (2) найти устройство по типу (реле, счетчики, датчики, диммеры, шлюзы и т.д.), (3) открыть локальное подробное описание."
---

# WB Catalog

## Счетчики и измерители электроэнергии

Семейство `WB-MAP` и `WB-MAP12H` — устройства для энергоменеджмента и мониторинга качества электропитания по Modbus RTU.
Модели отличаются числом каналов, типом измерений (мощность/энергия или только напряжение) и способом подключения.

### WB-MAP6S Modbus Power Meter
6-канальный счётчик семейства MAP для однофазных линий.
Подходит для многоконтурного мониторинга потребителей в небольших и средних щитах.
Полное описание: [WB-MAP6S_Modbus_Power_Meter.md](references/WB-MAP6S_Modbus_Power_Meter.md)

### WB-MAP12E Multi-channel Modbus Power Meter
12-канальная модель семейства MAP для многоканального энергоучёта.
Используется, когда нужно собрать детальную телеметрию по большому числу однофазных линий.
Полное описание: [WB-MAP12E_Multi-channel_Modbus_Power_Meter.md](references/WB-MAP12E_Multi-channel_Modbus_Power_Meter.md)

### WB-MAP3E Modbus Power Meter
Трехканальный счётчик мощности и энергии для задач локального энергоучёта.
Оптимален для мониторинга отдельных групп нагрузок и распределительных линий.
Полное описание: [WB-MAP3E_Modbus_Power_Meter.md](references/WB-MAP3E_Modbus_Power_Meter.md)

### WB-MAP3ET Modbus Power Meter With Transformers
Трехканальная модель с трансформаторами тока для гибкого выбора диапазона измерений.
Подходит для объектов, где требуется измерять токи выше стандартного прямого диапазона входов.
Полное описание: [WB-MAP3ET_Modbus_Power_Meter_With_Transformers.md](references/WB-MAP3ET_Modbus_Power_Meter_With_Transformers.md)

### WB-MAP3EV Modbus Three Phase Voltmeter
Трехфазный вольтметр WB-MAP3EV предназначен для мониторинга качества электропитания в однофазных и трехфазных сетях переменного тока.
Может измерять среднеквадратичные и пиковые значения фазных напряжений, межфазные углы, а также вычислять линейные напряжения на основе этих измерений.
Полное описание: [WB-MAP3EV_Modbus_Three_Phase_Voltmeter.md](references/WB-MAP3EV_Modbus_Three_Phase_Voltmeter.md)

### Power Meter WB-MAP12H
Многоканальный счётчик для технологического учёта и мониторинга потребителей в зданиях и щитах.
Подходит для задач, где нужно измерение параметров сети и энергии по нескольким каналам.
Устарел; замена — WB-MAP12E.
Полное описание: [WB-MAP12H_Power_Meter](references/WB-MAP12H_Power_Meter.md)

### WB-MAP3H Power Meter
Трехканальный счётчик из семейства MAP для мониторинга сети и учёта энергии.
Выбирается как компактный вариант для типовых щитовых задач автоматизации.
Устарел; замена — WB-MAP3E.
Полное описание: [WB-MAP3H_Power_Meter.md](references/WB-MAP3H_Power_Meter.md)

## Релейные модули

Семейство `WB-MR*` — модули релейной коммутации с управлением по RS-485/Modbus RTU.
Различия между моделями обычно в числе каналов, допустимой нагрузке, типе реле и дополнительных функциях (измерение, сценарные входы, специализированная логика).

### MR11/MR14: многоканальные реле для щитов

#### WB-MR11 Modbus Relay 11 Channel Module
11-канальный модуль для промышленной и домашней автоматизации.
Реле сгруппированы, что упрощает проводку при автоматизации освещения и управлении внешними контакторами.
Полное описание: [WB-MR11_Modbus_Relay_11_Channel_Module.md](references/WB-MR11_Modbus_Relay_11_Channel_Module.md)

#### WB-MR14 Modbus 14 Channel Relay Module
14-канальный модуль того же класса для задач с большим числом независимых линий.
Реле сгруппированы, что упрощает разводку в осветительных и распределительных схемах.
Полное описание: [WB-MR14_Modbus_14_Channel_Relay_Module.md](references/WB-MR14_Modbus_14_Channel_Relay_Module.md)

### MR3/MR6: силовые реле общего назначения

#### WB-MR3HV and WB-MR6HV Modbus Relay Modules
Линейка 3/6-канальных реле для коммутации силовой нагрузки общего назначения.
Поддерживаются типовые активные, индуктивные и емкостные нагрузки.
Полное описание: [WB-MR3HV_and_WB-MR6HV_Modbus_Relay_Modules.md](references/WB-MR3HV_and_WB-MR6HV_Modbus_Relay_Modules.md)

#### WB-MR3LV/I(K) and WB-MR6LV/I(K) Modbus Relay Modules
Мощные 3/6-канальные модули для нагрузки общего назначения.
Серия рассчитана в том числе на нагрузки с большими пусковыми токами.
Полное описание: [WB-MR3LV_I_K__and_WB-MR6LV_I_K__Modbus_Relay_Modules.md](references/WB-MR3LV_I_K__and_WB-MR6LV_I_K__Modbus_Relay_Modules.md)

#### WB-MR3LV/S and WB-MR6LV/S Modbus Relay Modules
3/6-канальные реле для промышленной и домашней автоматизации.
Используются для коммутации активных, индуктивных и емкостных нагрузок.
Полное описание: [WB-MR3LV_S_and_WB-MR6LV_S_Modbus_Relay_Modules.md](references/WB-MR3LV_S_and_WB-MR6LV_S_Modbus_Relay_Modules.md)

### MR6C/MR6CU: 6-канальные реле и их ревизии

#### WB-MR6C v.1 Modbus Relay Modules
Ранняя ревизия 6-канальной платформы MR6C для силовой коммутации.
Имеет 6 релейных выходов и дискретные входы для локального управления и сценариев.
Устарел; замена — WB-MR6C v.2.
Полное описание: [WB-MR6C_v.1_Modbus_Relay_Modules.md](references/WB-MR6C_v.1_Modbus_Relay_Modules.md)

#### WB-MR6C v.2 Modbus Relay Modules
6-канальная ревизия MR6C для управления осветительными и другими типовыми нагрузками до 10 А.
Используется как универсальный модуль релейного вывода в автоматизации.
Полное описание: [WB-MR6C_v.2_Modbus_Relay_Modules.md](references/WB-MR6C_v.2_Modbus_Relay_Modules.md)

#### WB-MR6C v.3 Modbus Relay Modules
Следующая ревизия платформы MR6C с тем же профилем применения.
Сохраняет совместимый сценарий использования: 6 каналов реле для типовых нагрузок до 10 А.
Полное описание: [WB-MR6C_v.3_Modbus_Relay_Modules.md](references/WB-MR6C_v.3_Modbus_Relay_Modules.md)

#### WB-MR6C/NC Modbus Relay Modules
Вариант серии MR6C/NC для задач с меньшей допустимой нагрузкой.
Номинальная нагрузка 2 А; предусмотрен вход аварийного отключения всей нагрузки.
Устарел; замена — WB-MR6C v.2.
Полное описание: [WB-MR6C_NC_Modbus_Relay_Modules.md](references/WB-MR6C_NC_Modbus_Relay_Modules.md)

#### WB-MR6CU v.2 Modbus Relay Modules
Ревизия MR6CU v.2 на 6 каналов с отдельным профилем схемотехники выходов.
Применяется в тех же задачах релейной автоматизации, что MR6C, но с отличиями по аппаратной части.
Полное описание: [WB-MR6CU_v.2_Modbus_Relay_Modules.md](references/WB-MR6CU_v.2_Modbus_Relay_Modules.md)

### Специализированные релейные модули

#### WB-MR6F Modbus Relay Module
Специализированный 2-канальный модуль для ступенчатого управления нагрузками.
Типовой сценарий: многоступенчатое управление вентиляторами и схожими исполнительными устройствами.
Устарел; замена — WB-MR6C v.2.
Полное описание: [WB-MR6F_Modbus_Relay_Module.md](references/WB-MR6F_Modbus_Relay_Module.md)

#### WB-MRM2-mini Modbus Relay Modules
Компактный 2-канальный релейный модуль для автоматизации зданий.
Поддерживает управление по Modbus и от внешних кнопок.
Полное описание: [WB-MRM2-mini_Modbus_Relay_Modules.md](references/WB-MRM2-mini_Modbus_Relay_Modules.md)

#### WB-MRPS6 Modbus Relay Modules
6-канальный модуль для силовой коммутации общего назначения.
Подходит для нагрузок с различным характером, включая индуктивные и емкостные.
Полное описание: [WB-MRPS6_Modbus_Relay_Modules.md](references/WB-MRPS6_Modbus_Relay_Modules.md)

#### WB-MRWL3 Modbus Relay Module
Модуль для коммутации мощной силовой нагрузки.
Типовые применения: группы розеток, двигатели и обогреватели.
Полное описание: [WB-MRWL3_Modbus_Relay_Module.md](references/WB-MRWL3_Modbus_Relay_Module.md)

#### WB-MRWM2 Modbus Relay Modules
Релейный модуль с коммутацией мощной нагрузки до 20 А.
Дополнительно измеряет RMS-напряжение и активную мощность на каналах.
Полное описание: [WB-MRWM2_Modbus_Relay_Modules.md](references/WB-MRWM2_Modbus_Relay_Modules.md)

#### WB-MRGBW-D Modbus LED Dimmer
4-канальная LED-модель в серии `WB-MR*` для RGB/RGBW/CCT/W-лент.
По назначению это диммер; оставлен здесь как устройство с префиксом `WB-MR`.
Устарел; замена — WB-LED v.1.
Полное описание: [WB-MRGBW-D_Modbus_LED_Dimmer.md](references/WB-MRGBW-D_Modbus_LED_Dimmer.md)

## Диммеры и управление светом

Семейство диммеров WB покрывает низковольтные LED-ленты и 230 В нагрузки.
Выбор модели зависит от типа источника света и требуемого выходного интерфейса.

### WB-LED v.1 Modbus LED Dimmer
WB-LED v.1 — 4-канальный диммер раннего поколения для RGB/RGBW/CCT/W-лент.
Подходит для сценариев, где нужен классический Modbus-диммер с гибкой настройкой ШИМ и входов.
Полное описание: [WB-LED_v.1_Modbus_LED_Dimmer.md](references/WB-LED_v.1_Modbus_LED_Dimmer.md)

### WB-MDM3 230V Modbus Dimmer
Трехканальный диммер WB-MDM3 предназначен для управления яркостью освещения (диммирования) осветительных приборов, питающихся от сети переменного тока с напряжением 230 В: ламп накаливания, а также поддерживающих функцию диммирования светодиодных ламп, драйверов светодиодных лент, электронных трансформаторов питания галогенных ламп и т.п.
В режиме диммирования по переднему фронту WB-MDM3 можно использовать для регулировки оборотов вентиляторов мощностью до 30 Вт.
Полное описание: [WB-MDM3_230V_Modbus_Dimmer.md](references/WB-MDM3_230V_Modbus_Dimmer.md)

## Аналоговые и дискретные I/O

Семейство включает модули ввода/вывода, счёта импульсов и специализированные устройства для водоснабжения.
Различия между моделями определяются типом сигналов (1-Wire, 4-20 мА, 0-10 В, дискретные входы, счёт импульсов).

### WB-M1W2 1-Wire to Modbus Temperature Measurement Module
WB-M1W2 — компактный преобразователь, предназначенный для опроса двух цифровых термометров 1-Wire (DS18B20) по протоколу Modbus RTU по шине RS-485.
Является средством измерений.
Устарел; замена — WB-M1W2 v.3.
Полное описание: [WB-M1W2_1-Wire_to_Modbus_Temperature_Measurement_Module.md](references/WB-M1W2_1-Wire_to_Modbus_Temperature_Measurement_Module.md)

### WB-M1W2 v.3 1-Wire to Modbus Temperature Measurement Module
WB-M1W2 v.3 — компактный модуль в подрозетник с двумя универсальными входами, которые могут работать в нескольких режимах.
Доступные режимы: 1-Wire — подключение датчиков DS18B20 по протоколу 1-Wire. На каждый вход можно подключить только один датчик; Счёт и детектирование нажатия — работа с импульсными выходами устройств, кнопками и выключателями.
Полное описание: [WB-M1W2_v.3_1-Wire_to_Modbus_Temperature_Measurement_Module.md](references/WB-M1W2_v.3_1-Wire_to_Modbus_Temperature_Measurement_Module.md)

### WB-MAI11 Modbus Analog Inputs
Модуль аналогового ввода WB-MAI11 предназначен для измерения аналоговых сигналов и подключения разных типов датчиков.
Основные функции: измерения напряжения; измерения тока.
Устарел; замена — WB-MAI6.
Полное описание: [WB-MAI11_Modbus_Analog_Inputs.md](references/WB-MAI11_Modbus_Analog_Inputs.md)

### WB-MAI2-mini/CC 4-20mA Modbus Analog Inputs
WB-MAI2-mini/CC — компактный аналоговый модуль ввода, предназначенный для измерения токового сигнала 4..20 мА по двум независимым каналам.
Управление модулем производится с контроллера или ПК по шине RS-485 командами по протоколу Modbus.
Устарел; замена — WB-MAI2-mini/CC v.3.
Полное описание: [WB-MAI2-mini_CC_4-20mA_Modbus_Analog_Inputs.md](references/WB-MAI2-mini_CC_4-20mA_Modbus_Analog_Inputs.md)

### WB-MAI2-mini/CC v.3 4-20mA Modbus Analog Inputs
WB-MAI2-mini/CC v.3 — компактный аналоговый модуль ввода, предназначенный для измерения токового сигнала 4..20 мА по двум независимым каналам.
Версия v.3 развивает линейку MAI2-mini/CC и совместима по базовому сценарию использования с предыдущей ревизией.
Полное описание: [WB-MAI2-mini_CC_v.3_4-20mA_Modbus_Analog_Inputs.md](references/WB-MAI2-mini_CC_v.3_4-20mA_Modbus_Analog_Inputs.md)

### WB-MAI6 Modbus Analog Inputs
Модуль ввода аналоговый WB-MAI6 предназначен для измерения термосопротивлений, преобразования сигналов датчиков с унифицированными сигналами тока и напряжения, измерения напряжения, и т.д.
Режим каждого входа выбирается программно при конфигурировании прибора.
Полное описание: [WB-MAI6_Modbus_Analog_Inputs.md](references/WB-MAI6_Modbus_Analog_Inputs.md)

### WB-MAO4 0-10V Modbus Analog Outputs
4-х канальный модуль аналогового вывода предназначен для управления устройствами сигналами 0-10 В или ШИМ с амплитудой импульсов 10 В (сервоприводами, приводами воздушных заслонок, клапанов и т.д.).
Управление модулем производится с контроллера или ПК по шине RS-485 командами по протоколу MODBUS.
Полное описание: [WB-MAO4_0-10V_Modbus_Analog_Outputs.md](references/WB-MAO4_0-10V_Modbus_Analog_Outputs.md)

### WB-MAO4-20mA Modbus Analog Outputs 0-20mA
4-х канальный модуль аналогового вывода предназначен для управления устройствами с интерфейсами 0-20 мА, 4-20 мА: частотными преобразователями, сервоприводами, приводами воздушных заслонок, клапанов и т.д.
Модуль управляется локально с кнопок и с контроллера по шине RS-485 командами по протоколу Modbus.
Полное описание: [WB-MAO4-20mA_Modbus_Analog_Outputs_0-20mA.md](references/WB-MAO4-20mA_Modbus_Analog_Outputs_0-20mA.md)

### WB-MCM8 Modbus Count Inputs
8-канальный модуль дискретных и счётных входов WB-MCM8 предназначен для подключения сигналов типа «сухой контакт» и «открытый коллектор» — кнопки, герконы и т.д.
для контроля состояния и подсчета количества срабатываний.
Полное описание: [WB-MCM8_Modbus_Count_Inputs.md](references/WB-MCM8_Modbus_Count_Inputs.md)

### WB-MWAC v.1 Modbus Water Consumption Metering and Leak Monitoring
Специализированный модуль WB-MWAC предназначен для обнаружения протечек воды в контролируемых помещениях, автоматического управления приводами запорных кранов, а также для учета расхода воды и подсчета количества импульсов, поступающих со входов импульсных счетчиков водоснабжения.
Подсчет импульсов осуществляется отдельным энергонезависимым модулем, который питается от батарейки.
Устарел; замена — WB-MWAC v.2.
Полное описание: [WB-MWAC_v.1_Modbus_Water_Consumption_Metering_and_Leak_Monitoring.md](references/WB-MWAC_v.1_Modbus_Water_Consumption_Metering_and_Leak_Monitoring.md)

### WB-MWAC v.2 Modbus Water Consumption Metering and Leak Monitoring
Специализированный модуль WB-MWAC v.2 предназначен для обнаружения протечек воды в контролируемых помещениях, автоматического управления приводами запорных кранов, а также для учета расхода воды и подсчета количества импульсов, поступающих со входов импульсных счетчиков водоснабжения.
Это обновлённая версия WB-MWAC с тем же функциональным профилем, но новой аппаратной ревизией.
Полное описание: [WB-MWAC_v.2_Modbus_Water_Consumption_Metering_and_Leak_Monitoring.md](references/WB-MWAC_v.2_Modbus_Water_Consumption_Metering_and_Leak_Monitoring.md)

## Датчики

Семейство `WB-MS/WB-MSW` — комбинированные датчики микроклимата и присутствия с интерфейсом Modbus RTU.
Конкретная модель выбирается по набору сенсоров и аппаратной ревизии.

### WB-MS v.2 Modbus Sensor
WB-MS v.2 — комбинированный цифровой датчик.
Датчик поддерживает измерения температуры, влажности, освещённости и концентрации летучих органических веществ (VOC) и подключение двух внешних цифровых датчиков типа DS18B20.
Полное описание: [WB-MS_v.2_Modbus_Sensor.md](references/WB-MS_v.2_Modbus_Sensor.md)

### WB-MSW v.3 Modbus Sensor
Комбинированный цифровой датчик температуры, влажности, освещенности, движения, уровня шума, концентрации CO2 и летучих органических соединений.
Оснащён ИК приемопередатчиком.
Устарел; замена — WB-MSW v.4.
Полное описание: [WB-MSW_v.3_Modbus_Sensor.md](references/WB-MSW_v.3_Modbus_Sensor.md)

### WB-MSW v.4 Modbus Sensor
Комбинированный цифровой датчик температуры, влажности, освещенности, движения, уровня шума, концентрации CO2 и летучих органических соединений.
Оснащён ИК-приемопередатчиком; v.4 — следующая аппаратная ревизия по отношению к v.3.
Полное описание: [WB-MSW_v.4_Modbus_Sensor.md](references/WB-MSW_v.4_Modbus_Sensor.md)

### WB-MSW2 Modbus Sensor
Модуль WB-MSW2 объединяет цифровые датчики температуры, влажности, освещённости и звукового давления.
При заказе можно выбрать комбинацию датчиков, устанавливаемых в модуль.
Устарел; замена — WB-MSW v.3.
Полное описание: [WB-MSW2_Modbus_Sensor.md](references/WB-MSW2_Modbus_Sensor.md)

## Шлюзы и преобразователи интерфейсов

Семейства `WB-MGE*` и `WB-MIO*` используются для выноса RS-485/WBIO-устройств и подключения их через Ethernet.
Ключевое отличие моделей — набор поддерживаемых транспортов и конструктивная реализация шлюза.

### WB-MGE v.1 Modbus-Ethernet Interface Converter
Преобразователи интерфейсов WB-MGE предназначены для удалённого подключения устройств Modbus RTU с интерфейсом RS-485 по Ethernet (протокол Modbus RTU over TCP).
Возможно прямое подключение контроллера к модулю, а также через локальную сеть или Интернет.
Устарел; замена — WB-MGE v.2.
Полное описание: [WB-MGE_v.1_Modbus-Ethernet_Interface_Converter.md](references/WB-MGE_v.1_Modbus-Ethernet_Interface_Converter.md)

### WB-MGE v.2 Modbus-Ethernet Interface Converter
Преобразователь интерфейса WB-MGE предназначен для подключения Modbus-устройств с интерфейсом RS-485 к контролеру или другому устройству через Ethernet-интерфейс по протоколам Modbus RTU over TCP и Modbus TCP.
Это развитие MGE v.1 с расширенной поддержкой Ethernet-сценариев и протокольных режимов.
Устарел; замена — WB-MGE v.3.
Полное описание: [WB-MGE_v.2_Modbus-Ethernet_Interface_Converter.md](references/WB-MGE_v.2_Modbus-Ethernet_Interface_Converter.md)

### WB-MGE v.3 Modbus Ethernet Gateway
Предназначен для подключения устройств с интерфейсом RS-485 и боковых модулей ввода-вывода WBIO к серверу автоматизации через Ethernet или Wi-Fi.
Сервером может быть контроллер Wiren Board или любой контроллер / компьютер с поддержкой нужных протоколов.
Полное описание: [WB-MGE_v.3_Modbus_Ethernet_Gateway.md](references/WB-MGE_v.3_Modbus_Ethernet_Gateway.md)

### WB-MIO Modbus Interface Converter
Преобразователь интерфейсов WB-MIO предназначен для удалённого подключения модулей ввода-вывода WBIO по протоколу Modbus по шине RS-485.
Устройство позволяет отделить модули ввода-вывода от контроллера Wiren Board и перенести их на другую DIN-рейку или в другой щит.
Полное описание: [WB-MIO_Modbus_Interface_Converter.md](references/WB-MIO_Modbus_Interface_Converter.md)

### WB-MIO-E v.1 Modbus Interface Converter
Преобразователь интерфейсов WB-MIO-E v.1 предназначен для удалённого подключения модулей ввода-вывода WBIO по протоколу Modbus по шине RS-485 или через Ethernet-интерфейс по протоколу Modbus RTU over TCP.
Устройство позволяет отделить модули ввода-вывода от контроллера Wiren Board и перенести их на другую DIN-рейку или в другой щит.
Устарел; замена — WB-MIO-E v.2.
Полное описание: [WB-MIO-E_v.1_Modbus_Interface_Converter.md](references/WB-MIO-E_v.1_Modbus_Interface_Converter.md)

### WB-MIO-E v.2 Modbus Interface Converter
Преобразователь интерфейсов WB-MIO-E v.2 — это составное устройство из WB-MIO и WB-MGE в одном корпусе.
С его помощью можно подключать модули ввода-вывода WBIO по протоколу Modbus по шине RS-485 или через Ethernet-интерфейс по протоколам Modbus RTU over TCP и Modbus TCP.
Устарел; замена — WB-MGE v.3.
Полное описание: [WB-MIO-E_v.2_Modbus_Interface_Converter.md](references/WB-MIO-E_v.2_Modbus_Interface_Converter.md)

## ИК-управление

Линейка `WB-MIR` — обучаемые ИК-приемопередатчики с Modbus-управлением по RS-485.
Версии v1/v2/v3 сохраняют общий сценарий применения и различаются ревизией платформы.

### WB-MIR v1 - Modbus IR Remote Control
Обучаемый модуль с ИК-приёмопередатчиком для управления по ИК-каналу различными устройствами, включая кондиционеры, телевизоры и т.п.
v1 — первая ревизия устройства, снятая с производства и замененная более новыми версиями.
Устарел; замена — WB-MIR v.2.
Полное описание: [WB-MIR_v1_-_Modbus_IR_Remote_Control.md](references/WB-MIR_v1_-_Modbus_IR_Remote_Control.md)

### WB-MIR v2 - Modbus IR Remote Control
Обучаемый модуль с ИК-приёмопередатчиком для управления по ИК-каналу различными устройствами, включая кондиционеры, телевизоры и т.п.
v2 — основная рабочая ревизия с тем же базовым назначением, что и v1.
Устарел; замена — WB-MIR v.3.
Полное описание: [WB-MIR_v2_-_Modbus_IR_Remote_Control.md](references/WB-MIR_v2_-_Modbus_IR_Remote_Control.md)

### WB-MIR v3 - Modbus IR Remote Control
Обучаемый модуль с ИК-приёмопередатчиком для управления по ИК-каналу различными устройствами, включая кондиционеры, телевизоры и т.п.
v3 — актуальная ревизия линейки MIR с совместимым подходом к интеграции в Modbus-системы.
Полное описание: [WB-MIR_v3_-_Modbus_IR_Remote_Control.md](references/WB-MIR_v3_-_Modbus_IR_Remote_Control.md)

## Холодильные Modbus-модули

Семейство `WB-REF-*` — сетевые карты для холодильных контроллеров (Danfoss, Carel, Eliwell).
Общее назначение: добавить интерфейс RS-485/Modbus RTU и подключить холодильную автоматику к Wiren Board или другому Modbus-мастеру.

### WB-REF-DF-178A Danfoss EKC 202 Modbus Module
Сетевая карта (модуль) для контроллера холодильного оборудования Danfoss, которая добавляет в него интерфейс RS-485 с поддержкой протокола Modbus RTU.
WB-REF-DF-178A можно использовать вместо оригинальной сетевой карты ModBus EKA 178A (084B8564) для подключения контроллера температуры Danfoss к контроллеру Wiren Board или другому оборудованию с поддержкой Modbus RTU.
Полное описание: [WB-REF-DF-178A_Danfoss_EKC_202_Modbus_Module.md](references/WB-REF-DF-178A_Danfoss_EKC_202_Modbus_Module.md)

### WB-REF-DF-ERC21 Danfoss ERC 21x Modbus Module
Сетевая карта (модуль) для контроллера холодильного оборудования Danfoss, которая добавляет в него интерфейс RS-485 с поддержкой протокола Modbus RTU.
Модель ориентирована на линейку Danfoss ERC 21x и совместимые схемы модернизации.
Полное описание: [WB-REF-DF-ERC21_Danfoss_ERC_21x_Modbus_Module.md](references/WB-REF-DF-ERC21_Danfoss_ERC_21x_Modbus_Module.md)

### WB-REF-U Carel and Eliwell Modbus Module
Сетевая карта для контроллеров холодильного оборудования Carel и Eliwell (Televis), которая добавляет в них интерфейс RS-485 с поддержкой протокола Modbus RTU.
WB-REF-U преобразует протоколы Carel и Eliwell в стандартный Modbus RTU, поэтому вы сможете подключить эти холодильные контроллеры к Wiren Board или другому оборудованию, поддерживающему Modbus RTU.
Полное описание: [WB-REF-U_Carel_and_Eliwell_Modbus_Module.md](references/WB-REF-U_Carel_and_Eliwell_Modbus_Module.md)

### WB-REF-U-CR Carel PYEZ/PJEZ Modbus Module
Сетевая карта (модуль) для контроллера холодильного оборудования Carel, которая добавляет в него интерфейс RS-485 с поддержкой протокола Modbus RTU.
Модель ориентирована на контроллеры Carel PYEZ/PJEZ и совместимые оригинальные интерфейсные карты.
Устарел; замена — WB-REF-U.
Полное описание: [WB-REF-U-CR_Carel_PYEZ_PJEZ_Modbus_Module.md](references/WB-REF-U-CR_Carel_PYEZ_PJEZ_Modbus_Module.md)

## Питание

### WB-UPS v.3 Backup power supply
WB-UPS v.3 – модуль бесперебойного питания на литий-ионных аккумуляторах.
Служит для поддержания работы контроллера, подключенных модулей и другой нагрузки при пропадании питания.
Полное описание: [WB-UPS_v.3_Backup_power_supply.md](references/WB-UPS_v.3_Backup_power_supply.md)
