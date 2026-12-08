# Monitor QCM para Raspberry Pi Pico

Con MicroPython instalado en la Pico (RP2040), copiá los siete archivos `.py`
a la raíz de la placa y reiniciala. La Pico ejecuta `main.py` al arrancar.

Girando la perilla se cambia de opción, valor o página. Presionándola se
selecciona, se confirma un ajuste o se vuelve al menú desde una medición.

- **Un cristal.** Las primeras 30 muestras establecen la frecuencia de
  referencia. Las páginas muestran el cambio de frecuencia y el espesor,
  la frecuencia y la temperatura, y un resumen de la configuración.
- **Dos cristales.** El cambio de frecuencia se calcula como sensor menos
  referencia. Para el cálculo de espesor se usa la frecuencia inicial del
  sensor. Las frecuencias de los dos canales también se imprimen por USB.

El espesor usa la ecuación de Sauerbrey y la densidad configurada. El área
queda disponible en el menú. La temperatura del NTC se muestra como dato
independiente. Los ajustes se mantienen hasta reiniciar la placa.

| Archivo | Función |
| --- | --- |
| `main.py` | Inicializa la placa y ejecuta el ciclo principal. |
| `config.py` | Pines GP, bus I²C y valores iniciales. |
| `frequency_counter.py` | Programas PIO y lectura del contador por canal. |
| `measurement.py` | Calibración, cálculo de espesor y lectura del NTC. |
| `encoder.py` | Lectura del giro y del pulsador con antirrebote. |
| `menu.py` | Navegación, edición de ajustes y páginas de medición. |
| `pico_i2c_lcd.py` | Controlador del LCD 16×2 con adaptador PCF8574. |
