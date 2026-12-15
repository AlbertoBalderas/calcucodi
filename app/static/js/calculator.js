let currentInput = '0';
let previousInput = '';
let operator = null;
let activeFolio = null;

const displayMain = document.getElementById('calc-display');
const displayHistory = document.getElementById('calc-history');
const ledStatus = document.getElementById('led-status');
const statusText = document.getElementById('status-text');

function updateDisplay() {
    displayMain.textContent = currentInput;
    displayHistory.textContent = previousInput + (operator ? ' ' + operator : '');
}

function appendNumber(num) {
    if (currentInput === '0' && num !== '.') {
        currentInput = num;
    } else {
        if (num === '.' && currentInput.includes('.')) return;
        if (currentInput.length < 10) {
            currentInput += num;
        }
    }
    updateDisplay();
}

function chooseOperator(op) {
    if (operator !== null) calculate();
    previousInput = currentInput;
    operator = op;
    currentInput = '0';
    updateDisplay();
}

function calculate() {
    if (operator === null || previousInput === '') return;
    const prev = parseFloat(previousInput);
    const curr = parseFloat(currentInput);
    let result = 0;

    switch (operator) {
        case '+': result = prev + curr; break;
        case '-': result = prev - curr; break;
        case '×': result = prev * curr; break;
        case '÷':
            if (curr === 0) {
                alert('No se puede dividir entre cero');
                clearAll();
                return;
            }
            result = prev / curr;
            break;
    }
    currentInput = String(Math.round(result * 100) / 100);
    operator = null;
    previousInput = '';
    updateDisplay();
}

function clearAll() {
    currentInput = '0';
    previousInput = '';
    operator = null;
    activeFolio = null;
    ledStatus.className = 'led-indicator';
    statusText.textContent = 'Listo para sumar';
    document.getElementById('qr-panel').classList.add('d-none');
    updateDisplay();
}

function playBuzzerBeep() {
    // Síntesis de buzzer piezoeléctrico (Web Audio API) simulando alerta sonora del ESP32
    try {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        const osc1 = ctx.createOscillator();
        const gain = ctx.createGain();
        osc1.type = 'square';
        osc1.frequency.setValueAtTime(1046.5, ctx.currentTime); // Do6
        osc1.frequency.setValueAtTime(1318.5, ctx.currentTime + 0.12); // Mi6
        gain.gain.setValueAtTime(0.15, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.4);
        osc1.connect(gain);
        gain.connect(ctx.destination);
        osc1.start();
        osc1.stop(ctx.currentTime + 0.4);
    } catch (e) {
        console.log('Audio no soportado:', e);
    }
}

async function generateCoDiQR() {
    if (operator !== null) calculate();
    const amount = parseFloat(currentInput);
    if (isNaN(amount) || amount <= 0) {
        alert('Ingresa o calcula un monto mayor a $0.00 antes de cobrar con CoDi.');
        return;
    }

    statusText.textContent = 'Generando QR CoDi...';
    ledStatus.className = 'led-indicator led-waiting';

    try {
        const response = await fetch('/calculadora/api/generar-qr', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ amount: amount })
        });
        const data = await response.json();

        if (!response.ok) {
            alert(data.error || 'Error al generar QR');
            clearAll();
            return;
        }

        activeFolio = data.folio;
        document.getElementById('qr-image').src = data.qr_image;
        document.getElementById('qr-amount').textContent = `$${data.amount} MXN`;
        document.getElementById('qr-folio').textContent = `Folio: ${data.folio}`;
        document.getElementById('qr-store').textContent = data.store_name;
        document.getElementById('qr-panel').classList.remove('d-none');
        document.getElementById('btn-simulate-pay').disabled = false;
        statusText.textContent = 'Esperando pago del cliente...';
    } catch (err) {
        console.error(err);
        alert('Error de conexión con el servidor.');
    }
}

async function simulateCustomerPayment() {
    if (!activeFolio) return;

    try {
        const response = await fetch(`/calculadora/api/confirmar-pago/${activeFolio}`, {
            method: 'POST'
        });
        const data = await response.json();
        if (response.ok) {
            ledStatus.className = 'led-indicator led-paid';
            statusText.textContent = `¡PAGO CONFIRMADO! ($${data.amount})`;
            document.getElementById('btn-simulate-pay').disabled = true;
            playBuzzerBeep();
        }
    } catch (err) {
        console.error(err);
    }
}
