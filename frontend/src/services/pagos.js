export function aCentavos(valor) {
  const texto = String(valor ?? "");
  if (!/^\d{1,12}(\.\d{1,2})?$/.test(texto)) return NaN;

  const [entero, decimal = ""] = texto.split(".");
  const centavos = Number(entero) * 100 + Number(decimal.padEnd(2, "0"));
  return Number.isSafeInteger(centavos) ? centavos : NaN;
}

export function calcularPago(saldo, recibido, metodo) {
  const saldoCentavos = aCentavos(saldo);
  const recibidoCentavos = aCentavos(recibido);
  if (
    !Number.isSafeInteger(saldoCentavos) || saldoCentavos <= 0
    || !Number.isSafeInteger(recibidoCentavos) || recibidoCentavos <= 0
    || (metodo !== "EFECTIVO" && recibidoCentavos > saldoCentavos)
  ) return null;

  const aplicado = Math.min(saldoCentavos, recibidoCentavos);
  return {
    recibido: recibidoCentavos / 100,
    aplicado: aplicado / 100,
    vuelto: (recibidoCentavos - aplicado) / 100,
    saldo: (saldoCentavos - aplicado) / 100,
  };
}

const clave = (atencion) => `restoflow_pago_pendiente_${atencion}`;

export function obtenerOperacion(atencion) {
  try {
    return JSON.parse(sessionStorage.getItem(clave(atencion)));
  } catch {
    return null;
  }
}

export function prepararOperacion(atencion, monto, metodo) {
  const centavos = aCentavos(monto);
  if (!Number.isSafeInteger(centavos) || centavos <= 0) {
    throw new Error("Ingrese un importe válido.");
  }
  const importe = (centavos / 100).toFixed(2);
  const existente = obtenerOperacion(atencion);

  if (existente) {
    if (existente.monto !== importe || existente.metodo !== metodo) {
      throw new Error("Existe un pago pendiente de confirmar. Reintenta la operación original.");
    }

    return existente;
  }

  const operacion = { monto: importe, metodo, operacion_id: crypto.randomUUID() };
  sessionStorage.setItem(clave(atencion), JSON.stringify(operacion));
  return operacion;
}

export function completarOperacion(atencion) {
  sessionStorage.removeItem(clave(atencion));
}
