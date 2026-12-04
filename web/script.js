document.addEventListener('DOMContentLoaded', () => {
    const inputMinutos = document.getElementById('minutos');
    const btnProgramar = document.getElementById('btn-programar');
    const btnCancelar = document.getElementById('btn-cancelar');
    const btnMinimizar = document.getElementById('btn-minimizar');
    const btnRestaurar = document.getElementById('btn-restaurar');
    const btnCerrar = document.getElementById('btn-cerrar');
    const estadoEl = document.getElementById('estado');
    const contadorEl = document.getElementById('contador');
    const imgTimerStop = document.getElementById('img-timer-stop');
    const imgTimerActive = document.getElementById('img-timer-active');
    const panelActivo = document.getElementById('panel-activo');
    const timerLabel = document.getElementById('timer-label');
    const containerEl = document.querySelector('.container');

    const DIMENSIONES = {
        reposo: { ancho: 360, alto: 435 },
        activo: { ancho: 360, alto: 525 },
        mensaje: { ancho: 360, alto: 350 }
    };

    let intervaloTimer = null;
    let timeoutOcultar = null;
    let tiempoObjetivo = null;
    let timerActivo = false;
    let modoFlotante = false;

    function aplicarDimension(clave, flotante = false) {
        const dim = DIMENSIONES[clave];
        if (dim && window.pywebview?.api?.configurar_ventana) {
            window.pywebview.api.configurar_ventana(dim.ancho, dim.alto, flotante);
        }
    }

    function ajustarVentanaFlotante() {
        requestAnimationFrame(() => {
            const rect = containerEl.getBoundingClientRect();
            const ancho = Math.ceil(rect.width) + 2;
            const alto = Math.ceil(rect.height) + 2;
            if (ancho > 2 && alto > 2 && window.pywebview?.api?.configurar_ventana) {
                window.pywebview.api.configurar_ventana(ancho, alto, true);
            }
        });
    }

    function activarModoFlotante() {
        if (!timerActivo) return;
        modoFlotante = true;
        document.body.classList.add('modo-flotante');
        ajustarVentanaFlotante();
    }

    function restaurarModoNormal() {
        if (!modoFlotante) return;
        modoFlotante = false;
        document.body.classList.remove('modo-flotante');
        aplicarDimension(timerActivo ? 'activo' : 'reposo', false);
    }

    function formatearTiempo(totalSegundos) {
        const hrs = Math.floor(totalSegundos / 3600);
        const mins = Math.floor((totalSegundos % 3600) / 60);
        const secs = totalSegundos % 60;
        return [hrs, mins, secs]
            .map(v => String(v).padStart(2, '0'))
            .join(':');
    }

    function actualizarVistaTimer() {
        const restanteMs = tiempoObjetivo - Date.now();
        if (restanteMs <= 0) {
            contadorEl.innerText = '00:00:00';
            clearInterval(intervaloTimer);
            intervaloTimer = null;
            return;
        }
        const segundosRestantes = Math.ceil(restanteMs / 1000);
        contadorEl.innerText = formatearTiempo(segundosRestantes);
    }

    function limpiarTemporizadores() {
        if (intervaloTimer) {
            clearInterval(intervaloTimer);
            intervaloTimer = null;
        }
        if (timeoutOcultar) {
            clearTimeout(timeoutOcultar);
            timeoutOcultar = null;
        }
    }

    function restablecerVistaInicial() {
        limpiarTemporizadores();
        tiempoObjetivo = null;
        modoFlotante = false;
        document.body.classList.remove('modo-flotante');
        panelActivo.style.display = 'none';
        imgTimerActive.style.display = 'block';
        imgTimerStop.style.display = 'block';
        timerLabel.style.display = 'block';
        contadorEl.classList.remove('activo', 'mensaje');
        contadorEl.innerText = '00:00:00';
        aplicarDimension('reposo', false);
    }

    function iniciarContador(segundos) {
        limpiarTemporizadores();
        imgTimerStop.style.display = 'none';
        imgTimerActive.style.display = 'block';
        panelActivo.style.display = 'flex';
        timerLabel.style.display = 'block';
        tiempoObjetivo = Date.now() + (segundos * 1000);
        contadorEl.classList.remove('mensaje');
        contadorEl.classList.add('activo');
        actualizarVistaTimer();
        intervaloTimer = setInterval(actualizarVistaTimer, 250);
        if (modoFlotante) {
            ajustarVentanaFlotante();
        } else {
            aplicarDimension('activo', false);
        }
    }

    function mostrarMensajeCancelado(mensaje) {
        limpiarTemporizadores();
        tiempoObjetivo = null;
        modoFlotante = false;
        document.body.classList.remove('modo-flotante');
        imgTimerStop.style.display = 'none';
        imgTimerActive.style.display = 'none';
        panelActivo.style.display = 'flex';
        timerLabel.style.display = 'none';
        contadorEl.classList.remove('activo');
        contadorEl.classList.add('mensaje');
        contadorEl.innerText = mensaje;
        aplicarDimension('mensaje', false);

        timeoutOcultar = setTimeout(() => {
            restablecerVistaInicial();
        }, 1500);
    }

    function sincronizarControles(activo) {
        timerActivo = Boolean(activo);
        btnCancelar.disabled = !timerActivo;
        btnMinimizar.disabled = !timerActivo;
        btnMinimizar.title = timerActivo ? 'Modo flotante' : 'Disponible al programar un apagado';
        btnProgramar.disabled = timerActivo;
        inputMinutos.disabled = timerActivo;
    }

    async function iniciar() {
        const mins = inputMinutos.value;
        const res = await window.pywebview.api.programar_apagado(mins);
        estadoEl.innerText = res.mensaje;
        sincronizarControles(res.activo);

        if (res.activo && res.segundos > 0) {
            iniciarContador(res.segundos);
        }
    }

    async function cancelar() {
        const res = await window.pywebview.api.cancelar_apago();
        sincronizarControles(res.activo);

        if (!res.activo) {
            estadoEl.innerText = '';
            mostrarMensajeCancelado(res.mensaje);
        } else {
            estadoEl.innerText = res.mensaje;
        }
    }

    async function restaurarEstadoPrevio() {
        const estado = await window.pywebview.api.obtener_estado();
        sincronizarControles(estado.activo);
        if (estado.activo && estado.segundos > 0) {
            estadoEl.innerText = estado.mensaje;
            iniciarContador(estado.segundos);
        } else {
            aplicarDimension('reposo', false);
        }
    }

    // Evita que pywebview-drag-region capture clics sobre los botones
    [btnMinimizar, btnCerrar, btnRestaurar].forEach(btn => {
        btn.addEventListener('mousedown', e => e.stopPropagation());
    });

    btnProgramar.addEventListener('click', iniciar);
    btnCancelar.addEventListener('click', cancelar);
    btnMinimizar.addEventListener('click', activarModoFlotante);
    btnRestaurar.addEventListener('click', restaurarModoNormal);
    btnCerrar.addEventListener('click', () => window.pywebview?.api?.cerrar_app());

    if (window.pywebview?.api) {
        restaurarEstadoPrevio();
    } else {
        window.addEventListener('pywebviewready', restaurarEstadoPrevio);
    }
});