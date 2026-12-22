from struct import pack as sp, unpack as su
import warnings

def snd_cmd(cmd:bytes):
    return cmd

# Вакуумные клапаны
def changeVacValve(id:int, is_open:bool):
    if isinstance(id, int) and isinstance(is_open, bool):
        if 1 <= id <= 4:
            return snd_cmd(b'\x00' + sp(">2B", id, int(is_open)))
        raise ValueError("incorrect vacuum valve number")
    raise TypeError

def openVacValve(id):
    return snd_cmd(changeVacValve(id, True))

def closeVacValve(id):
    return snd_cmd(changeVacValve(id, False))

# Включение насоса
def startPumpForvacuum():
    return snd_cmd(b'\x01\x01\x01')
def stopPumpForvacuum():
    return snd_cmd(b'\x01\x01\x00')
def startPumpTurbo():
    return snd_cmd(b'\x01\x02\x01')
def stopPumpTurbo():
    return snd_cmd(b'\x01\x02\x00')
def startPumpCryo():
    return snd_cmd(b'\x01\x03\x01')
def stopPumpCryo():
    return snd_cmd(b'\x01\x03\x00')

# Вращение
def setSunAngle(N: int):
    '''в градусах'''
    if isinstance(N, int):
        N = N % 360
        return snd_cmd(b'\x02\x01\x00' + sp(">h", N))

def rotateSunAt(N: int):
    '''в градусах'''
    if isinstance(N, int):
        N = N % 360
        return snd_cmd(b'\x02\x01\x01' + sp(">h", N))

def spinSunForever(N: float):
    warnings.warn("spining forewer sun motor")
    '''в градусах'''
    if isinstance(N, float):
        return snd_cmd(b'\x02\x01\x02' + sp(">f", N))

def setMoonAngle(N: int):
    '''в градусах'''
    if isinstance(N, int):
        N = N % 360
        return snd_cmd(b'\x02\x02\x00' + sp(">h", N))

def rotateMoonAt(N: int):
    '''в градусах'''
    if isinstance(N, int):
        N = N % 360
        return snd_cmd(b'\x02\x02\x01' + sp(">h", N))

def spinMoonForever(N: float):
    '''в градусах'''
    if isinstance(N, float):
        return snd_cmd(b'\x02\x02\x02' + sp(">f", N))

def stopSun():
    warnings.warn("stoping sun motor")
    return snd_cmd(b"\x02\x03")

def stopMoon():
    return snd_cmd(b"\x02\x04")

# регулятор расхода газа
def setMFCFlow(gas: int, flow: int):
    '''0 - Ar, 1 - N2, 2 - O2'''
    if isinstance(gas, int) and isinstance(flow, int):
        if 0 <= gas <= 2:
            if 0 <= flow <= 2000:
                return snd_cmd(b'\x03\01' + sp(">BH", gas, flow))
            raise ValueError("gas flow not in 0-2000 bananas")
        raise ValueError("incorrect gas number, allow 0-2")
    raise TypeError

def stopMFC():
    return snd_cmd(b'\x03\x02')

def startMFC(mode: int=0):
    '''для запуска режима 0 нужно задать установку в бананах с помощью setMFCFlow
для запуска режима 1 нужно установить доли с помощью setMFCFlow
для запуска режима 2 нужно установить доли с помощью setMFCFlow и общее давление на датчике
для запуска режима 3 нужно установить парциальные давления(их доли)
'''
    if isinstance(mode, int):
        if mode == 0:
            return snd_cmd(b'\x03\x03\x00')
        raise ValueError("unsupported mode")
    raise TypeError

# Нагреватель
def setHeaterPower(power: int):
    if isinstance(power, int):
        if 0 <= power <= 100:
            return snd_cmd(b'\x04\01' + sp(">B", power))
        raise ValueError("heater power not in 0-100")
    raise TypeError

def setHeaterTempPID(temp: int):
    if isinstance(temp, int):
        if 0 <= temp <= 2500:
            return snd_cmd(b'\x04\01' + sp(">H", temp))
        raise ValueError("heater temp not in 0-2500")
    raise TypeError


def stopHeater():
    return snd_cmd(b'\x04\x03')

def startHeater(mode: int=0):
    '''для запуска режима 0 нужно задать установку в бананах с помощью setMFCFlow
для запуска режима 1 нужно установить доли с помощью setMFCFlow
для запуска режима 2 нужно установить доли с помощью setMFCFlow и общее давление на датчике
для запуска режима 3 нужно установить парциальные давления(их доли)
'''
    if isinstance(mode, int):
        if mode == 0:
            return snd_cmd(b'\x04\x04' + sp(">B", mode))
        raise ValueError("unsupported mode")
    raise TypeError

# Вода
def stopCooler():
    return snd_cmd(b"\x05\x01")

def startCooler():
    return snd_cmd(b"\x05\x02")

def closeWaterValve20():
    return snd_cmd(b"\x05\x03")

def openWaterValve20():
    return snd_cmd(b"\x05\x04")

def stopWaterPump():
    return snd_cmd(b"\x05\x05")

def startWaterPump():
    return snd_cmd(b"\x05\x06")

def closeWaterValve(N):
    '''0 - v21, 1 - v22, 2 - v23, 3 - v24, 4 - v25, 5 - v26, 6 - v27'''
    if isinstance(N, int):
        if 0 <= N <= 6:
            return snd_cmd(b"\x05\x07" + sp(">B", N))
        raise ValueError("valve not in 0-6")
    raise TypeError

def openWaterValve(N):
    '''0 - v21, 1 - v22, 2 - v23, 3 - v24, 4 - v25, 5 - v26, 6 - v27'''
    if isinstance(N, int):
        if 0 <= N <= 6:
            return snd_cmd(b"\x05\x08" + sp(">B", N))
        raise ValueError("valve not in 0-6")
    raise TypeError

# ВЧ