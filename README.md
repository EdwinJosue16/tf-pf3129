# Criptografía cuántica en tres actos: RSA, Shor y BB84

Trabajo Final del curso PF-3129 Mecánica Cuántica para Computación, Universidad de Costa Rica, II Ciclo 2026.

**Estudiantes:** Edwin Brenes Cambronero (B51187) y Jorge Chavarría Herrera (B82073)

El programa es una simulación de consola que muestra, en tres actos, cómo la computación cuántica puede romper el cifrado actual y cómo también puede proteger la comunicación:

1. **Proteger:** Bob le envía a Alice un mensaje cifrado, usando RSA para proteger la clave.
2. **Atacar:** Eve rompe RSA con el algoritmo de Shor y lee el mensaje.
3. **Defender:** Alice y Bob acuerdan la clave con el protocolo BB84, que permite detectar a Eve.

## Requisitos

- Linux o macOS
- Python 3.8 o superior
- NumPy (se instala en el paso 3)
- Git (opcional, para descargar el proyecto)

## Instalación

Los comandos se ejecutan en una terminal.

### 1. Descargar el proyecto

```bash
git clone https://github.com/EdwinJosue16/tf-pf3129.git
cd tf-pf3129
```

Si no tiene Git, use **Code > Download ZIP** en la página del repositorio, descomprima el archivo y abra la terminal en esa carpeta.

### 2. Crear y activar un entorno virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar NumPy

```bash
python -m pip install numpy
```

## Ejecución

Desde la carpeta `tf-pf3129` y con el entorno virtual activo:

```bash
python src/quantum_crypto_story.py
```

El programa ejecuta los tres actos seguidos y muestra un resumen al final. Los mensajes en pantalla están en inglés.

### Opciones

| Opción | Qué hace |
|---|---|
| `--step` | Hace una pausa después de cada acto; se continúa con Enter. |
| `--seed NÚMERO` | Usa los mismos números aleatorios en cada ejecución, para poder repetir los resultados. Los tiempos del primer acto siempre varían. |
| `--help` | Muestra la ayuda. |

Por ejemplo, para ver los actos uno por uno y con resultados repetibles:

```bash
python src/quantum_crypto_story.py --step --seed 42
```

### Resultado esperado

La ejecución termina con este resumen:

```text
==========================================================================
SUMMARY
==========================================================================
  1. Today   : RSA protects the session key because factoring is classically hard.
  2. Quantum : Shor factors fast, so recorded RSA traffic can be decrypted.
  3. Answer  : BB84 shares keys with photons; eavesdropping shows up as errors.
```

## Problemas comunes

| Mensaje | Solución |
|---|---|
| `No module named 'numpy'` | Active el entorno virtual (paso 2) e instale NumPy (paso 3). |
| `python: command not found` | Active el entorno virtual (paso 2) o use `python3` en lugar de `python`. |
| `Shor did not succeed; try another seed` | El algoritmo de Shor es probabilístico y puede fallar, aunque es poco común. Ejecute el programa de nuevo o use otro valor en `--seed`. |
