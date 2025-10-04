import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select


# ==== FUNCIONES AUXILIARES ====
def crear_carpeta(caso):
    ruta = os.path.join("capturas", caso)
    os.makedirs(ruta, exist_ok=True)
    return ruta


def tomar_captura(driver, carpeta, paso):
    archivo = os.path.join(carpeta, f"paso_{paso}.png")
    driver.save_screenshot(archivo)
    print(f"[OK] Captura guardada: {archivo}")


def abrir_calculadora():
    driver = webdriver.Chrome()  # Asegúrate de tener el driver
    driver.maximize_window()
    driver.get("https://testsheepnz.github.io/BasicCalculator.html")
    return driver


def set_valores(driver, a, b, build="0", operacion="Add", integer_only=False):
    # seleccionar build (prototipo)
    Select(driver.find_element(By.ID, "selectBuild")).select_by_value(build)

    # ingresar valores
    driver.find_element(By.ID, "number1Field").clear()
    driver.find_element(By.ID, "number1Field").send_keys(str(a))
    driver.find_element(By.ID, "number2Field").clear()
    driver.find_element(By.ID, "number2Field").send_keys(str(b))
    time.sleep(2)

    # seleccionar operación
    Select(driver.find_element(By.ID, "selectOperationDropdown")).select_by_visible_text(operacion)

    # checkbox integer
    check = driver.find_element(By.ID, "integerSelect")
    if integer_only and not check.is_selected():
        check.click()
    elif not integer_only and check.is_selected():
        check.click()
    time.sleep(2)


def calcular(driver):
    driver.find_element(By.ID, "calculateButton").click()
    time.sleep(1)  # darle tiempo a refrescar el resultado
    return driver.find_element(By.ID, "numberAnswerField").get_attribute("value")


# ==== CASOS DE PRUEBA ====
def caso_suma():
    carpeta = crear_carpeta("caso_1_suma")
    driver = abrir_calculadora()
    tomar_captura(driver, carpeta, 1)
    time.sleep(2)

    set_valores(driver, 5, 3, build="0", operacion="Add")
    tomar_captura(driver, carpeta, 2)
    time.sleep(2)

    resultado = calcular(driver)
    tomar_captura(driver, carpeta, 3)
    time.sleep(2)

    print("Resultado esperado: 8, Obtenido:", resultado)
    driver.quit()
    time.sleep(2)


def caso_division_cero():
    carpeta = crear_carpeta("caso_2_division_cero")
    driver = abrir_calculadora()
    tomar_captura(driver, carpeta, 1)
    time.sleep(2)

    set_valores(driver, 10, 0, build="0", operacion="Divide")
    tomar_captura(driver, carpeta, 2)
    time.sleep(2)

    resultado = calcular(driver)
    tomar_captura(driver, carpeta, 3)
    time.sleep(2)

    print("Resultado esperado: Error, Obtenido:", resultado)
    driver.quit()
    time.sleep(2)


def caso_caracter_invalido():
    carpeta = crear_carpeta("caso_3_caracter_invalido")
    driver = abrir_calculadora()
    tomar_captura(driver, carpeta, 1)
    time.sleep(2)

    set_valores(driver, "a", 5, build="1", operacion="Add")
    tomar_captura(driver, carpeta, 2)
    time.sleep(2)

    resultado = calcular(driver)
    tomar_captura(driver, carpeta, 3)
    time.sleep(2)

    print("Resultado esperado: error/NaN, Obtenido:", resultado)
    driver.quit()
    time.sleep(2)


def caso_concatenar():
    carpeta = crear_carpeta("caso_4_concatenar")
    driver = abrir_calculadora()
    tomar_captura(driver, carpeta, 1)
    time.sleep(2)

    set_valores(driver, "12", "34", build="2", operacion="Concatenate")
    tomar_captura(driver, carpeta, 2)
    time.sleep(2)

    resultado = calcular(driver)
    tomar_captura(driver, carpeta, 3)
    time.sleep(2)

    print("Resultado esperado: 1234, Obtenido:", resultado)
    driver.quit()
    time.sleep(2)


def caso_negativos():
    carpeta = crear_carpeta("caso_5_negativos")
    driver = abrir_calculadora()
    tomar_captura(driver, carpeta, 1)
    time.sleep(2)

    set_valores(driver, -5, 3, build="3", operacion="Add")
    tomar_captura(driver, carpeta, 2)
    time.sleep(2)

    resultado = calcular(driver)
    tomar_captura(driver, carpeta, 3)
    time.sleep(2)

    print("Resultado esperado: -2, Obtenido:", resultado)
    driver.quit()
    time.sleep(2)


def caso_decimales_con_integer():
    carpeta = crear_carpeta("caso_6_decimales_con_integer")
    driver = abrir_calculadora()
    tomar_captura(driver, carpeta, 1)
    time.sleep(2)

    set_valores(driver, 5.7, 2.3, build="4", operacion="Add", integer_only=True)
    tomar_captura(driver, carpeta, 2)
    time.sleep(2)

    resultado = calcular(driver)
    tomar_captura(driver, carpeta, 3)
    time.sleep(2)

    print("Resultado esperado: truncado/redondeado, Obtenido:", resultado)
    driver.quit()
    time.sleep(2)


def caso_decimales_sin_integer():
    carpeta = crear_carpeta("caso_7_decimales_sin_integer")
    driver = abrir_calculadora()
    tomar_captura(driver, carpeta, 1)
    time.sleep(2)

    set_valores(driver, 5.7, 2.3, build="5", operacion="Add", integer_only=False)
    tomar_captura(driver, carpeta, 2)
    time.sleep(2)

    resultado = calcular(driver)
    tomar_captura(driver, carpeta, 3)
    time.sleep(2)

    print("Resultado esperado: 8.0, Obtenido:", resultado)
    driver.quit()
    time.sleep(2)


def caso_overflow():
    carpeta = crear_carpeta("caso_8_overflow")
    driver = abrir_calculadora()
    tomar_captura(driver, carpeta, 1)
    time.sleep(2)

    set_valores(driver, 9999999999, 9999999999, build="6", operacion="Multiply")
    tomar_captura(driver, carpeta, 2)
    time.sleep(2)

    resultado = calcular(driver)
    tomar_captura(driver, carpeta, 3)
    time.sleep(2)

    print("Resultado esperado: número muy grande, Obtenido:", resultado)
    driver.quit()
    time.sleep(2)


def caso_vacios():
    carpeta = crear_carpeta("caso_9_vacios")
    driver = abrir_calculadora()
    tomar_captura(driver, carpeta, 1)
    time.sleep(2)

    set_valores(driver, "", "", build="7", operacion="Add")
    tomar_captura(driver, carpeta, 2)
    time.sleep(2)

    resultado = calcular(driver)
    tomar_captura(driver, carpeta, 3)
    time.sleep(2)

    print("Resultado esperado: vacío/error, Obtenido:", resultado)
    driver.quit()
    time.sleep(2)


# ==== MAIN ====
if __name__ == "__main__":
    casos = [
        caso_suma,
        caso_division_cero,
        caso_caracter_invalido,
        caso_concatenar,
        caso_negativos,
        caso_decimales_con_integer,
        caso_decimales_sin_integer,
        caso_overflow,
        caso_vacios
    ]

    for caso in casos:
        print(f"\n--- Ejecutando {caso.__name__} ---")
        caso()

    print("\n✅ Todas las pruebas completadas.")

