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
python src/main.py
```

El programa ejecuta los tres actos seguidos y muestra un resumen al final. Los mensajes en pantalla están en inglés.

### Opciones

| Opción | Qué hace |
|---|---|
| `--step` | Hace una pausa después de cada acto, hasta que se presione Enter. |
| `--seed N` | Usa los mismos números aleatorios en cada ejecución. `N` es un número entero, por ejemplo, 42. |
| `--help` | Muestra la ayuda del programa, en inglés. |

Las opciones se pueden combinar:

```bash
python src/main.py --step --seed 42
```

#### `--step`

**Propósito:** leer cada acto con calma, presentar el programa o tomar capturas de pantalla.

**Limitaciones:**

- Necesita una terminal en la que se pueda presionar Enter.
- La pausa ocurre al final de cada acto, no durante este.
- No cambia los resultados.

#### `--seed N`

**Propósito:** repetir una ejecución, ya sea para comparar resultados o para encontrar errores. Sin esta opción, cada ejecución es distinta.

**Limitaciones:**

- `N` debe ser un número entero mayor o igual a 0.
- Los tiempos del primer acto, y los años que se estiman a partir de ellos, siempre cambian.
- Los resultados pueden cambiar con otras versiones de Python o NumPy.
- Solo fija los valores aleatorios. El mensaje, las claves RSA y la cantidad de fotones son siempre los mismos.
- Si el algoritmo de Shor falla con una semilla, siempre fallará con ella; se debe usar otra.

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

## Pruebas unitarias

Comprueban que el programa siga funcionando después de un cambio. No requieren instalar nada más:

```bash
python -m unittest
```

Si todo está bien, el resultado termina en `OK`.

## Estructura del código

```text
src/
├── main.py              # punto de entrada: ejecuta los tres actos en orden
└── quantum_crypto/
    ├── cli.py           # opciones y ayuda del programa
    ├── config.py        # parámetros de la simulación
    ├── console.py       # mensajes en pantalla
    ├── symmetric.py     # cifrado del mensaje
    ├── rsa.py           # claves y cifrado RSA
    ├── factoring.py     # números primos y factorización clásica
    ├── shor.py          # algoritmo de Shor
    ├── bb84.py          # protocolo BB84
    └── acts/            # los tres actos: protect, attack y defend
tests/                   # pruebas unitarias
```

## Problemas comunes

| Mensaje | Solución |
|---|---|
| `No module named 'numpy'` | Active el entorno virtual (paso 2) e instale NumPy (paso 3). |
| `python: command not found` | Active el entorno virtual (paso 2) o use `python3` en lugar de `python`. |
| `Shor did not succeed; try another seed` | El algoritmo de Shor es probabilístico y puede fallar, aunque es poco común. Ejecute el programa de nuevo o use otro valor en `--seed`. |
