import os
import time
from playwright.sync_api import sync_playwright

# URL de la calculadora
URL = "https://testsheepnz.github.io/BasicCalculator.html"

# Diccionario de casos de prueba con operaciones y valores esperados
PRUEBAS = {
    "caso_1_suma": {
        "operacion": "Add",
        "valores": ("5", "3"),
        "esperado": "8"
    },
    "caso_2_division_cero": {
        "operacion": "Divide",
        "valores": ("5", "0"),
        "esperado": "Divide by zero error!"
    },
    "caso_3_caracter_invalido": {
        "operacion": "Add",
        "valores": ("a", "5"),
        "esperado": "NaN"
    },
    "caso_4_concatenar": {
        "operacion": "Concatenate",
        "valores": ("Hola", "Mundo"),
        "esperado": "HolaMundo"
    },
    "caso_5_negativos": {
        "operacion": "Multiply",
        "valores": ("-2", "4"),
        "esperado": "-8"
    }
}

# Crear carpeta base de capturas
def crear_carpeta_base():
    carpeta = "capturas"
    if not os.path.exists(carpeta):
        os.mkdir(carpeta)
    return carpeta

# Crear carpeta para cada caso
def crear_subcarpeta(base, caso):
    ruta = os.path.join(base, caso)
    if not os.path.exists(ruta):
        os.mkdir(ruta)
    return ruta

# Caso de prueba genérico
def ejecutar_prueba(page, caso, datos, carpeta):
    valor1, valor2 = datos["valores"]
    operacion = datos["operacion"]
    esperado = datos["esperado"]

    print(f"\n[INFO] Ejecutando {caso} -> Operación: {operacion}")

    # Paso 1: llenar valores
    page.fill("#number1Field", valor1)
    page.fill("#number2Field", valor2)
    page.screenshot(path=os.path.join(carpeta, "paso_1.png"))

    # Paso 2: seleccionar operación
    page.select_option("#selectOperationDropdown", label=operacion)
    page.screenshot(path=os.path.join(carpeta, "paso_2.png"))

    # Paso 3: calcular
    page.click("#calculateButton")
    time.sleep(1)  # pequeño delay para que cargue el resultado
    resultado = page.input_value("#numberAnswerField")  # 👈 cambio importante
    page.screenshot(path=os.path.join(carpeta, "paso_3.png"))

    # Validar resultado
    assert resultado == esperado, f"Esperado {esperado} pero fue {resultado}"
    print(f"[OK] {caso} -> Esperado: {esperado} | Obtenido: {resultado} ✅")

# Función principal
def main():
    carpeta_base = crear_carpeta_base()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(URL)

        for caso, datos in PRUEBAS.items():
            carpeta = crear_subcarpeta(carpeta_base, caso)
            ejecutar_prueba(page, caso, datos, carpeta)

        browser.close()

if __name__ == "__main__":
    main()
