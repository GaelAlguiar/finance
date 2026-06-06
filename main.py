from fastapi import FastAPI
import yfinance as yf
import threading
import time
import os

app = FastAPI()
latest_price = None           # Último precio ajustado
raw_price = None              # Precio real sin ajustar
previous_price = None         # Precio anterior para comparar
last_update_time = None       # Último timestamp de cambio
price_lock = threading.Lock()


def refrescar_precio():
    global latest_price, raw_price, previous_price, last_update_time

    ticker = yf.Ticker("MXN=X")
    data = ticker.history(period="1d")
    if data.empty:
        return False

    new_price = float(data["Close"].iloc[-1])
    now = time.time()
    with price_lock:
        if new_price != raw_price:
            previous_price = raw_price
        raw_price = new_price
        latest_price = new_price + 0.05
        last_update_time = now
    return True

# Función para actualizar el precio periódicamente
def actualizar_precio():
    while True:
        refrescar_precio()
        time.sleep(5)

# Iniciar el hilo de actualización al arrancar el servidor
if os.environ.get("FINANCE_DISABLE_BACKGROUND") != "1":
    threading.Thread(target=actualizar_precio, daemon=True).start()

@app.get("/precio")
def obtener_precio():
    if latest_price is None:
        refrescar_precio()

    if latest_price is not None:
        # Verifica si el precio no ha cambiado en más de 10 segundos
        if last_update_time and time.time() - last_update_time > 20:
            refrescar_precio()
            if last_update_time and time.time() - last_update_time > 20:
                return {"MXN=X": latest_price, "stale": True}
        return {"MXN=X": latest_price, "stale": False}
    return {"error": "No se pudo obtener el precio."}


@app.get("/health")
def health():
    return {"ok": True, "service": "finance"}
