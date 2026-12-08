import { describe, expect, it } from "vitest";
import { aCentavos, calcularPago } from "./pagos";

describe("Conversión monetaria", () => {
  it("Convierte soles a céntimos", () => {
    expect(aCentavos("64.00")).toBe(6400);
    expect(aCentavos("21.33")).toBe(2133);
  });

  it("Rechaza valores negativos", () => {
    expect(aCentavos("-10.00")).toBeNaN();
  });

  it("Rechaza más de dos decimales", () => {
    expect(aCentavos("10.999")).toBeNaN();
  });
});

describe("Cálculo de pagos", () => {
  it("Calcula el vuelto en efectivo", () => {
    expect(calcularPago("64.00", "100.00", "EFECTIVO")).toEqual({
      recibido: 100, aplicado: 64, vuelto: 36, saldo: 0,
    });
  });

  it("Acepta un pago exacto", () => {
    expect(calcularPago("64.00", "64.00", "EFECTIVO")).toEqual({
      recibido: 64, aplicado: 64, vuelto: 0, saldo: 0,
    });
  });

  it("Calcula un pago parcial", () => {
    expect(calcularPago("64.00", "30.00", "EFECTIVO")).toEqual({
      recibido: 30, aplicado: 30, vuelto: 0, saldo: 34,
    });
  });

  it.each(["YAPE", "TARJETA", "PLIN"])("Rechaza excedentes con %s", (metodo) => {
    expect(calcularPago("64.00", "100.00", metodo)).toBeNull();
  });

  it("Acepta un pago electrónico exacto", () => {
    expect(calcularPago("64.00", "64.00", "YAPE")).toEqual({
      recibido: 64, aplicado: 64, vuelto: 0, saldo: 0,
    });
  });

  it("Rechaza importes iguales a cero", () => {
    expect(calcularPago("64.00", "0.00", "EFECTIVO")).toBeNull();
  });

  it("Rechaza pagos sin saldo pendiente", () => {
    expect(calcularPago("0.00", "10.00", "EFECTIVO")).toBeNull();
  });
});
