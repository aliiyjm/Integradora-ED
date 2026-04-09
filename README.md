# Calculadora de Ecuaciones Diferenciales por Laplace

Aplicacion en Python para resolver ecuaciones diferenciales ordinarias de primer y segundo orden usando la transformada de Laplace.

## Lo que hace

- Permite capturar cualquier ecuacion diferencial lineal de primer o segundo orden.
- Acepta condiciones iniciales `y(0)` y `y'(0)` cuando corresponda.
- Resuelve la ecuacion usando transformada de Laplace.
- Muestra el procedimiento paso a paso dentro de la interfaz.
- Presenta la solucion final `y(t)` y su grafica.

## Archivos principales

- `CalculadoraEcuaciones.py`: interfaz de escritorio en Tkinter.
- `laplace_solver.py`: motor simbolico con SymPy.

## Requisitos

- Python 3.14 o compatible
- Dependencias del archivo `requirements.txt`

## Instalacion

```bash
python -m pip install -r requirements.txt
```

## Ejecucion

```bash
python CalculadoraEcuaciones.py
```

## Como usar la aplicacion

1. Escribe la ecuacion diferencial en el campo principal.
2. Captura `y(0)`.
3. Si la ecuacion es de segundo orden, captura tambien `y'(0)`.
4. Indica el limite de tiempo para la grafica.
5. Presiona `Resolver`.

## Lo que muestra la interfaz

- Orden detectado de la ecuacion.
- Solucion final `y(t)`.
- Procedimiento paso a paso:
  - ecuacion interpretada
  - transformada de Laplace
  - sustitucion de condiciones iniciales
  - despeje de `Y(s)`
  - transformada inversa
- Grafica de la solucion

## Sintaxis recomendada

- Derivada primera: `y'`
- Derivada segunda: `y''`
- Trigonometricas: `sin(t)`, `cos(t)`
- Exponenciales: `e^t` o `exp(t)`
- Escalon unitario: `Heaviside(t)`
- Raices: `sqrt(t)`
- Multiplicacion implicita: `2y`, `3y'`

## Ejemplos para probar

1. `y' + 2y = 0`, `y(0) = 1`
2. `y'' + 3y' + 2y = 0`, `y(0) = 0`, `y'(0) = 1`
3. `y' - y = e^t`, `y(0) = 1`
4. `y'' + y = sin(t)`, `y(0) = 0`, `y'(0) = 0`
5. `y' + y = Heaviside(t)`, `y(0) = 0`
6. `y'' + y = sqrt(t)`, `y(0) = 0`, `y'(0) = 0`

## Nota

La aplicacion esta enfocada en ecuaciones lineales de primer y segundo orden, que son las que solicita el documento del proyecto integrador. Si la ecuacion no es lineal o no usa una sintaxis compatible con SymPy, la app mostrara un mensaje de error para corregir la entrada.
