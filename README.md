# Microbalanza de cristal de cuarzo (QCM)

Instrumento desarrollado como parte de una tesis de Ingeniería Electrónica en la Facultad de Ingeniería de la Universidad de Buenos Aires (FIUBA). El proyecto mide cambios en la frecuencia de resonancia de un cristal de cuarzo para estimar el espesor de una película depositada sobre él.

![Render frontal de la QCM V1 con las pistas visibles](docs/img/qcm-v1-pistas.png)

*QCM V1. Render de KiCad del diseño de la revisión más reciente. El montaje y los ensayos de esta revisión están pendientes.*

## Cómo funciona

- **Excitación del cristal.** Un oscilador Pierce por canal mantiene la oscilación del cristal. La señal acondicionada pasa al contador.
- **Adquisición.** Una Raspberry Pi Pico mide la frecuencia con sus periféricos PIO. El firmware permite trabajar con un cristal sensor o con un segundo cristal como referencia. También puede incorporar la lectura de temperatura con un termistor NTC.
- **Visualización.** La interfaz de PC se comunica con la Pico por USB serie. Grafica la frecuencia, su variación respecto de la referencia, el espesor estimado y la temperatura cuando está habilitada. Las mediciones se pueden exportar a CSV.

## Hardware

El repositorio incluye los diseños de los primeros osciladores y de una revisión anterior de la placa. La **QCM V1**, presentada arriba mediante un render, integra dos canales de oscilación, la Raspberry Pi Pico y conectores para los cristales y termistores. La placa también incorpora un zócalo microSD y una EEPROM.

## Archivos del proyecto

| Carpeta | Contenido |
| --- | --- |
| [Circuitos y PCB](Circuitos%20-%20PCBs/Circuitos%20-%20PCBs/) | Esquemáticos y diseños KiCad de los prototipos publicados. |
| [Firmware para Raspberry Pi Pico](C%C3%B3digos/Raspberry/) | Código MicroPython para medición de frecuencia, termometría y caracterización. |
| [Aplicaciones de PC](C%C3%B3digos/PC/) | Interfaz de adquisición y herramientas de caracterización térmica. |
| [Mediciones](Mediciones/) | Registros de ensayos y caracterización. |

## Probar la adquisición por USB

1. Cargá el [firmware de dos canales](C%C3%B3digos/Raspberry/QCM%202%20canales%20v1/qcm_dual_channel.py) como `main.py` en una Raspberry Pi Pico con MicroPython.
2. Abrí el [visualizador](C%C3%B3digos/PC/Visualizador%20v1/qcm_gui.py) en la PC. Necesita Python 3, PyQt5, pyqtgraph y pyserial.
3. Seleccioná el puerto serie, elegí el modo de medición y calibrá la referencia antes de iniciar la adquisición.

## Autor

Walter Aguirre · Facultad de Ingeniería, Universidad de Buenos Aires.
