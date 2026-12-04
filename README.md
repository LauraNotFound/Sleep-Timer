# 🌙 Ayos — Sleep Timer para Windows

<img width="1438" height="1300" alt="icono" src="https://github.com/user-attachments/assets/19a07035-793e-49bd-85d6-21ffcd972910" />

Aplicación de escritorio ligera y portable para programar el apagado automático de una laptop o PC en Windows, desarrollada con **Python**, **PyWebView** e interfaz personalizada en **HTML, CSS y JavaScript**.

---

## 🖼️ Vistas de la aplicación

> Crea una carpeta `screenshots/` en la raíz de tu repositorio y guarda tus capturas con estos nombres para que se muestren automáticamente:

| Vista inicial | Temporizador activo | Apagado cancelado |
| :---: | :---: | :---: |
| ![Vista inicial](<img width="432" height="527" alt="view-1" src="https://github.com/user-attachments/assets/79ec2fed-9fe0-4537-a63e-ede1b67ab3ff" />
) | ![Temporizador activo](<img width="432" height="527" alt="view-2" src="https://github.com/user-attachments/assets/1e71cf92-cfcd-457b-b158-43c491366540" />
) | ![Apagado cancelado](<img width="432" height="527" alt="view-3" src="https://github.com/user-attachments/assets/2ddc6493-deb7-4162-ae3a-b25373a5f31c" />
) |
| Selección de minutos con el contador oculto y botón de cancelar deshabilitado. | Cuenta regresiva `HH:MM:SS` en tiempo real y controles bloqueados mientras corre el timer. | Confirmación visual que reemplaza al reloj y desaparece tras 7 segundos. |

---

## ✨ Características

* **Apagado nativo y silencioso:** Ejecuta `C:\Windows\System32\shutdown.exe` (`/s /t` y `/a`) en segundo plano sin abrir ventanas de consola.
* **Cuenta regresiva precisa:** Calcula el tiempo restante contra la marca de tiempo objetivo (`Date.now()`) para evitar desfases si la pantalla se suspende.
* **Interfaz reactiva por estado:**
  * El recuadro del temporizador permanece oculto hasta que se programa un apagado.
  * Mientras el temporizador está activo, se bloquean el campo de minutos y el botón de programar para evitar tareas duplicadas.
  * Al cancelar, se muestra el aviso *"Apagado cancelado."* en el visor principal durante 7 segundos antes de volver al estado inicial.
* **Diseño personalizado sin bordes (`frameless`):** Barra superior arrastrable (`pywebview-drag-region`) y paleta oscura inspirada en el descanso nocturno.
* **100 % portable:** Empaquetable en un único archivo `ayos.exe` que se ejecuta con doble clic sin requerir instalación ni tener Python instalado.

---

## 🛠️ Tecnologías utilizadas

* **Backend y puente nativo:** Python 3, `pywebview`, `subprocess`
* **Frontend:** HTML5, CSS3 (Grid/Flexbox, `tabular-nums`), JavaScript (ES6+)
* **Empaquetado e ícono:** PyInstaller, Pillow

---

## 📁 Estructura del proyecto

```text
ayos/
├── web/
│   └── index.html          # Estructura, estilos y lógica del contador
├── screenshots/            # Capturas de pantalla de la interfaz
│   ├── vista-inicial.png
│   ├── temporizador-activo.png
│   └── apagado-cancelado.png
├── ayos.py                 # Ventana nativa y ejecución de comandos de Windows
└── icono.ico               # Ícono personalizado del ejecutable
```

---

## 🚀 Ejecución en entorno local

1. **Crea y activa un entorno virtual en Windows:**
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. **Instala las dependencias:**
   ```powershell
   pip install pywebview pyinstaller pillow
   ```

3. **Ejecuta la aplicación:**
   ```powershell
   python ayos.py
   ```

---

## 📦 Generar el ejecutable portable (`.exe`)

Para compilar la aplicación en un único archivo independiente con su ícono incrustado:

```powershell
pyinstaller --clean --noconsole --onefile --icon="icono.ico" --add-data "web;web" ayos.py
```

El ejecutable final se generará en `dist/ayos.exe` y puede moverse directamente al escritorio o a una unidad USB.
