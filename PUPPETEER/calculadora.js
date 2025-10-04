// pruebas.js
const fs = require('fs');
const path = require('path');
const puppeteer = require('puppeteer');

const URL = "https://testsheepnz.github.io/BasicCalculator.html";
const ROOT_CAPTURE_DIR = path.join(__dirname, 'capturas');

// --- Helpers ---
function ensureDirSync(dir) {
    if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
}

function crearCarpeta(index, nombre) {
    const pref = String(index).padStart(2, '0');
    const folderName = `${pref}_${nombre}`;
    const ruta = path.join(ROOT_CAPTURE_DIR, folderName);
    ensureDirSync(ruta);
    return ruta;
}

// --- Ejecuta un único caso de prueba ---
async function ejecutarPrueba(browser, index, caso) {
    const carpeta = crearCarpeta(index, caso.nombre);
    const page = await browser.newPage();
    page.setDefaultTimeout(20000);

    // Reenviar consola de la página al terminal para depuración
    page.on('console', msg => {
        try { console.log(`[PAGE ${caso.nombre}] ${msg.text()}`); } catch(e) {}
    });

    try {
        console.log(`[INFO] Iniciando caso ${index}: ${caso.nombre}`);
        await page.goto(URL, { waitUntil: 'networkidle2' });
        await page.waitForSelector('#number1Field', { visible: true });
        await page.screenshot({ path: path.join(carpeta, '1_pantalla_inicial.png') });

        // Limpiar campos (aseguramos que queden vacíos)
        await page.evaluate(() => {
            const n1 = document.querySelector('#number1Field');
            const n2 = document.querySelector('#number2Field');
            const ans = document.querySelector('#numberAnswerField');
            if (n1) n1.value = '';
            if (n2) n2.value = '';
            if (ans) ans.value = '';
        });

        // Ingresar número 1 (esperar visible por si tarda)
        await page.waitForSelector('#number1Field', { visible: true });
        await page.click('#number1Field', { clickCount: 3 }).catch(()=>{});
        await page.type('#number1Field', String(caso.num1));
        await page.screenshot({ path: path.join(carpeta, '2_numero1.png') });

        // Ingresar número 2
        await page.waitForSelector('#number2Field', { visible: true });
        await page.click('#number2Field', { clickCount: 3 }).catch(()=>{});
        await page.type('#number2Field', String(caso.num2));
        await page.screenshot({ path: path.join(carpeta, '3_numero2.png') });

        // Seleccionar operación
        await page.select('#selectOperationDropdown', String(caso.operacion));
        await page.screenshot({ path: path.join(carpeta, '4_operacion.png') });

        // Clic en calcular
        await page.click('#calculateButton');

        // Esperar que el campo de resultado tenga algo (hasta 5s)
        await page.waitForFunction(() => {
            const el = document.querySelector('#numberAnswerField');
            return !!el && el.value.trim().length > 0;
        }, { timeout: 5000 }).catch(() => { /* tiempo excedido: se seguirá leyendo lo que haya */ });

        // darle un pequeño tiempo extra para seguridad visual
        await page.waitForTimeout(300);

        // Captura del resultado
        await page.screenshot({ path: path.join(carpeta, '5_resultado.png') });

        // Leer resultado
        const resultado = await page.$eval('#numberAnswerField', el => el.value.trim()).catch(()=>'');

        // Guardar un log simple dentro de la carpeta del caso
        const resumen = `esperado: ${caso.esperado} \nobtenido: ${resultado}\n`;
        fs.writeFileSync(path.join(carpeta, 'resultado.txt'), resumen, 'utf8');

        if (resultado === caso.esperado) {
            console.log(`[OK] ${caso.nombre}: esperado=${caso.esperado} -> obtenido=${resultado}`);
        } else {
            console.error(`[FAIL] ${caso.nombre}: esperado=${caso.esperado} -> obtenido=${resultado}`);
        }
    } catch (err) {
        console.error(`[ERROR] Caso ${caso.nombre} ->`, err);
        // tomar screenshot de error si es posible
        try {
            await page.screenshot({ path: path.join(carpeta, 'error_al_ejecutar.png') });
        } catch (e) {}
    } finally {
        await page.close().catch(()=>{});
    }
}

// --- Main ---
(async () => {
    try {
        ensureDirSync(ROOT_CAPTURE_DIR);

        const casos = [
            { nombre: "caso_1_suma", num1: 5, num2: 3, operacion: "0", esperado: "8" },
            { nombre: "caso_2_resta", num1: 10, num2: 4, operacion: "1", esperado: "6" },
            { nombre: "caso_3_multiplicacion", num1: 7, num2: 6, operacion: "2", esperado: "42" },
            { nombre: "caso_4_division", num1: 20, num2: 5, operacion: "3", esperado: "4" },
            { nombre: "caso_5_division_cero", num1: 5, num2: 0, operacion: "3", esperado: "Divide by zero error!" }
        ];

        const browser = await puppeteer.launch({
            headless: false,
            args: ['--no-sandbox', '--disable-setuid-sandbox']
        });

        // Ejecutar secuencialmente (IMPORTANTE: await dentro del for)
        for (let i = 0; i < casos.length; i++) {
            await ejecutarPrueba(browser, i + 1, casos[i]);
        }

        await browser.close();
        console.log('FIN. Revisa la carpeta "capturas" con subcarpetas por caso.');
    } catch (fatal) {
        console.error('ERROR FATAL:', fatal);
        process.exit(1);
    }
})();

// Capturar errores no manejados para que no se cierre bruscamente
process.on('unhandledRejection', (reason, p) => {
    console.error('Unhandled Rejection at:', p, 'reason:', reason);
});
process.on('uncaughtException', err => {
    console.error('Uncaught Exception thrown:', err);
});
