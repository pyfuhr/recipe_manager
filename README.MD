# INSTALLING
```bash
# using pip
sudo apt update
sudo apt install python3 python3-pip python3-venv
python3 -m venv .venv
source .venv/bin/activate
pip install pyqt6
# using uv
uv sync
```

![gui](images/output.gif)

Реализовать интерпретатор:
1. Компилятор (I1): набор команд (python библиотека для байт кода - каждая функция из неё вызывает генерацию байткода)
2. Виртуальная мишина (I2) - преобразует байт код непосредственно в команды для SCADA, а также вызывает проверки (ошибки L3) + дублирует ошибки L2 и L1 для компилятора
реализовать gui для выбора рецептов, а также выводить (подсвечивать) строку исполняемой функции. 

# Описание байткода
## Открытие клапанов
params:
+ int8_t state: 0 - close, 1 - open

opcodes:
+ 0x0001 - клапан V1 | openVacValve(1), closeVacValve(1)
+ 0x0002 - клапан V2 | openVacValve(2), closeVacValve(2)
+ 0x0003 - клапан V3 | openVacValve(3), closeVacValve(3)
+ 0x0004 - клапан V4 | openVacValve(4), closeVacValve(4)

aliases:
+ openV1(), ... -> openVacValve(1), ...
+ closeV1(), ... -> closeVacValve(1), ...
## Включение насоса
params:
+ int8_t state: 0 - stop, 1 - start

opcodes:
+ 0x0101 - Форвакуум | startPumpForvacuum(), stopPumpForvacuum()
+ 0x0102 - ТМН | startPumpTurbo(), stopPumpTurbo()
+ 0x0103 - крионасос | startPumpCryo(), stopPumpCryo()
## Вращение
params:
+ int8_t type: 0 - установить на угол, 1 -  повернуть на угол, 2 - непрерывное вращение
+ int16_t value:
	+ если стоит 0 или 1 - угол поворота (- для поворота против часовой, если указана установка против часовой, то берется по модулю 360)
	+ если установлен 2 - скорость вращения

opcodes:
+ 0x0201 - солнечная передача | setSunAngle(N), rotateSunAt(N), spinSunForever(N) # static raise warning if spin sun forever
+ 0x0202 - лунная передача | setMoonAngle(N), rotateMoonAt(N), spinMoonForever(N)
---
opcodes:
+ 0x0203 - солнечная передача | stopSunSpin() # static raise warning because shouldnt spin forever
+ 0x0204 - лунная передача | stopMoonSpin()
## Регуляторы расхода газа
params:
+ int8_t gas: 0-2
+ int16_t value

opcodes:
+ 0x0301 - установить расход газа | setMFCFlow(N1, N2)

aliases:
+ setArFlow(N2) -> setMFCFlow(0, N2)
+ setN2Flow(N2) -> setMFCFlow(1, N2)
+ setO2Flow(N2) -> setMFCFlow(2, N2)
---
opcodes:
+ 0x0302 - закрыть клапан в камеру | stopMFC()
---
params:
+ int8_t mode (0 - сырые бананы, 1 - доли относитель общего потока, 2 - доли относительно далвения, 3 - контроль по АОГ) __TODO__

opcodes:
+ 0x0303 - открыть клапан в камеру | startMFC(mode)
---
params:
+ int16_t total_flow - общий (0-6000)

opcodes:
+ 0x0304 - установить общий поток | setMFCTotalFlow(flow) __TODO__
---
params:
+ int_t gas - газ (0-2), float part_press - парциальное давление

opcodes:
+ 0x0305 - установить парциальное давление газа | setMFCPartPress(gas, part_press) __TODO__
---
params:
+ int_t gas - газ (0-2), int8_t part - доля газа (0-255)

opcodes:
+ 0x0306 - установить долю газа | setMFCPartFlow(gas, part) __TODO__

## Нагреватель
params:
+ int16_t value

opcodes:
+ 0x0401 - установить температуру нагревателя | setHeaterPower(N)
---
params:
+ int16_t value

opcodes:
+ 0x0402 - установить температуру нагревателя для ПИД | setHeaterTempPID(N)
---
opcodes:
+ 0x0403 - выключить нагрев | stopHeater()
---
params:
+ int8_t mode: 0-1 (0 - по сырой мощности, 1 - по пид регулятору)

opcodes:
+ 0x0404 - включить нагрев | startHeater(mode)

## Вода
opcodes:
+ 0x0501 - выключить кулер внешнего контура охлаждения | stopCooler()
+ 0x0502 - включить кулер внешнего контура охлаждения | startCooler()
+ 0x0503 - закрыть V20 (внешний контур охлаждения) | closeWaterValve20()
+ 0x0504 - открыть V20 (внешний контур охлаждения)| openWaterValve20()
+ 0x0505 - выключить насос внешнего контура охлаждения | stopWaterPump()
+ 0x0506 - включить насос внешнего контура охлаждения | startWaterPump()
---
params:
+ int8_t valve: 0-6 (V21-27 соответственно)

opcodes:
+ 0x0507 - закрыть кран охлаждения | closeWaterValve(N1)
+ 0x0508 - открыть кран охлаждения | openWaterValve(N1)

aliases:
+ closeV21(), ... -> closeWaterValve(0), ...
+ openV21(), ... -> openWaterValve(0), ...
## ВЧ
params:
+ int8_t generator: 0-2

opcodes:
+ 0x0601 - выключить генератор | stopRFGenerator(N1)
+ 0x0602 - включить генератор | startRFGenerator(N1)
---
params:
+ int8_t generator: 0-2
+ int16_t power: 0-N

opcodes:
+ 0x0603 - установить мощность генератор | setRFGeneratorPower(N1, N2)
---
params:
+ int8_t generator: 0-2
+ int16_t master: 0, 1

opcodes:
+ 0x0604 - установить ведомость генератор | setRFGeneratorMaster(N1), setRFGeneratorSlave(N1)
---
params:
+ int8_t generator: 0-2
+ int16_t frequence: 0-65535

opcodes:
+ 0x0605 - установить частоту ШИМ генератора | setRFGeneratorFreq(N1, N2)
---
params:
+ int8_t generator: 0-2
+ int16_t duty: 0-65535

opcodes:
+ 0x0606 - установить скавжность ШИМ генератора | setRFGeneratorDuty(N1, N2)
---
params:
+ int8_t generator: 0-2
+ int16_t p0: 0-65535

opcodes:
+ 0x0607 - установить мощность при низком ШИМ генератора | setRFGeneratorP0(N1, N2)