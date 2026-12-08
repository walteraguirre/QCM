"""Invierte el firmware adjunto; los resultados son estimaciones, no datos crudos.

Fuente: f_vs_T_03_11_26.csv y firmware QCM del usuario (03/11/2026).
La temperatura se guardo a 0.01 C, lo que limita la precision reconstruida.
"""
import csv
import math
from pathlib import Path

SH_A = 1.9648148223e-05
SH_B = 3.0869406086e-04
SH_C = -1.3403841252e-07
R_FIJA = 100_000.0
ADC_MAX = 65535.0
VCC = 3.3  # Valor nominal supuesto; el firmware no mide la alimentacion.


def invertir_temperatura(temp_c):
    """Busca ln(R) en el intervalo fisico del ADC limitado por el firmware."""
    objetivo = 1.0 / (temp_c + 273.15)
    lo = math.log(R_FIJA / (ADC_MAX - 1))
    hi = math.log(R_FIJA * (ADC_MAX - 1))
    def modelo(x):
        return SH_A + SH_B*x + SH_C*x**3
    # El modelo es estrictamente creciente en este intervalo.
    if not modelo(lo) <= objetivo <= modelo(hi):
        raise ValueError(f'Temperatura fuera del intervalo invertible: {temp_c}')
    for _ in range(70):
        mid = (lo + hi) / 2
        if modelo(mid) < objetivo:
            lo = mid
        else:
            hi = mid
    resistencia = math.exp((lo + hi) / 2)
    adc = ADC_MAX * resistencia / (R_FIJA + resistencia)
    tension = VCC * adc / ADC_MAX
    return resistencia, adc, tension


def main():
    base = Path(__file__).resolve().parent
    entrada = base / 'f_vs_T_03_11_26.csv'
    salida = base / 'f_vs_T_03_11_26_reconstruido.csv'
    with entrada.open(newline='', encoding='utf-8-sig') as archivo:
        lector = csv.DictReader(archivo)
        originales = list(lector.fieldnames)
        filas = list(lector)
    nuevas = ['resistencia_estimada_ohm', 'tension_estimada_v',
              'adc_promedio_estimado_u16']
    error_max = 0.0
    for fila in filas:
        temperatura = float(fila['temperatura_c'])
        r, adc, v = invertir_temperatura(temperatura)
        valores = [r, v, adc]
        fila.update({k: f'{valor:.9f}' for k, valor in zip(nuevas, valores)})
        # Verificacion independiente hacia adelante, desde el ADC reconstruido.
        r_check = R_FIJA * adc / (ADC_MAX - adc)
        x = math.log(r_check)
        t_check = 1 / (SH_A + SH_B*x + SH_C*x**3) - 273.15
        error_max = max(error_max, abs(t_check - temperatura))
    assert error_max < 1e-8, error_max
    with salida.open('w', newline='', encoding='utf-8') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=originales + nuevas)
        escritor.writeheader()
        escritor.writerows(filas)
    print(f'CSV generado: {salida.name}; filas: {len(filas)}')
    print(f'Error maximo de inversion: {error_max:.3e} C')
    print('ADC: promedio estimado de 20 lecturas read_u16; tension con VCC=3.3 V.')
    return salida


if __name__ == '__main__':
    main()
