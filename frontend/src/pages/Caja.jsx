import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { X, CheckCircle2 } from "lucide-react";
import { usePolling } from "../hooks/usePolling";
import { api, money } from "../services/api";
import {
  aCentavos, calcularPago, obtenerOperacion, prepararOperacion, completarOperacion,
} from "../services/pagos";
import { Notice, useAction, Status } from "../components/Common";
import { useAuth } from "../contexts/Auth";

export default function Caja() {
  const [params, setParams] = useSearchParams();
  const atencionId = params.get("atencion");
  const turnos = usePolling("turnos/"),
    atenciones = usePolling("atenciones/"),
    at = usePolling(atencionId ? `atenciones/${atencionId}/` : null),
    act = useAction(),
    { user } = useAuth();
  const [initial, setInitial] = useState("0"),
    [n, setN] = useState(2),
    [parts, setParts] = useState([]),
    [monto, setMonto] = useState(""),
    [metodo, setMetodo] = useState("EFECTIVO"),
    [closed, setClosed] = useState(null),
    [ultimoPago, setUltimoPago] = useState(null),
    [pagoPendiente, setPagoPendiente] = useState(null);
  const pendiente = pagoPendiente?.atencionId === atencionId ? pagoPendiente?.operacion : null;

  useEffect(() => {
    const operacion = atencionId ? obtenerOperacion(atencionId) : null;
    setPagoPendiente(operacion ? { atencionId, operacion } : null);
    setMonto(operacion?.monto ?? "");
    if (operacion) setMetodo(operacion.metodo);
    setParts([]);
  }, [atencionId]);
  const t = turnos.data?.find((x) => x.activo),
    a = at.data,
    canCash = ["Administrador", "Cajero"].includes(user.rol);
  const saldo = Math.max(0, (aCentavos(a?.total ?? "0.00") - aCentavos(a?.pagado ?? "0.00")) / 100);
  const vistaPago = calcularPago(saldo.toFixed(2), monto, metodo);
  const pagoBloqueado = act.busy || Boolean(pendiente);
  const refresh = () => {
    turnos.refresh();
    atenciones.refresh();
    at.refresh();
  };

  function cambiarMonto(valor) {
    setMonto(valor);
    setUltimoPago(null);
  }

  function registrarPago() {
    if (!a || !canCash || (!pendiente && (a.estado !== "POR_COBRAR" || !vistaPago))) return;

    act.run(async () => {
      const id = a.id;
      const operacion = prepararOperacion(id, pendiente?.monto ?? monto, pendiente?.metodo ?? metodo);
      setPagoPendiente({ atencionId, operacion });

      try {
        const { data } = await api.post(`atenciones/${id}/pagar/`, operacion);
        completarOperacion(id);
        setPagoPendiente(null);
        setUltimoPago(data);
        setMonto("");
        setParts([]);
        refresh();
      } catch (error) {
        const status = error.response?.status;
        if (status === 400 || (!pendiente && [401, 403].includes(status))) {
          completarOperacion(id);
          setPagoPendiente(null);
          refresh();
        }

        throw error;
      }
    });
  }

  return (
    <section className="panel operational-panel cash-panel">
      <h1>Caja y precuentas</h1>
      <Notice error={act.error || at.error || turnos.error || atenciones.error} />

      {canCash && (
        <div className="cash-bar">
          {t ? (
            <>
              <b>Turno #{t.id} abierto</b>
              <button
                disabled={act.busy}
                onClick={() =>
                  act.run(async () => {
                    if (!confirm("¿Cerrar turno?")) return;
                    setClosed((await api.post(`turnos/${t.id}/cerrar/`)).data);
                    refresh();
                  })
                }
              >
                Cerrar caja
              </button>
            </>
          ) : (
            <>
              <label>
                Saldo inicial
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  value={initial}
                  onChange={(e) => setInitial(e.target.value)}
                />
              </label>
              <button
                disabled={act.busy}
                onClick={() =>
                  act.run(async () => {
                    await api.post("turnos/abrir/", { saldo_inicial: initial });
                    setClosed(null);
                    refresh();
                  })
                }
              >
                Abrir turno
              </button>
            </>
          )}
        </div>
      )}

      {closed && (
        <div
          className="modal-backdrop"
          role="presentation"
          onClick={(e) => {
            if (e.target === e.currentTarget) setClosed(null);
          }}
        >
          <div
            className="modal-card"
            role="dialog"
            aria-modal="true"
            aria-labelledby="cierre-modal-title"
          >
            <div className="modal-header">
              <h2 id="cierre-modal-title">
                <CheckCircle2 size={22} /> Cierre de caja #{closed.turno.id}
              </h2>
              <button
                type="button"
                className="secondary icon-btn"
                onClick={() => setClosed(null)}
                aria-label="Cerrar ventana de cierre de caja"
              >
                <X size={18} />
              </button>
            </div>
            <div className="modal-body">
              <div className="line">
                <span>Turno cerrado</span>
                <b>#{closed.turno.id}</b>
              </div>
              <div className="line">
                <span>Ventas</span>
                <b>{money(closed.total)}</b>
              </div>
              <div className="line total">
                <b>Efectivo esperado</b>
                <b>{money(closed.efectivo_esperado)}</b>
              </div>
            </div>
            <div className="modal-footer">
              <button type="button" onClick={() => setClosed(null)}>
                Aceptar
              </button>
            </div>
          </div>
        </div>
      )}

      <label>
        Atención
        <select
          value={atencionId || ""}
          disabled={pagoBloqueado}
          onChange={(e) => {
            setUltimoPago(null);
            setParams(e.target.value ? { atencion: e.target.value } : {});
          }}
        >
          <option value="">Selecciona una mesa</option>
          {atenciones.data
            ?.filter((x) => x.estado !== "CERRADA" || String(x.id) === atencionId || (canCash && obtenerOperacion(x.id)))
            .map((x) => (
              <option key={x.id} value={x.id}>
                Mesa {x.mesa_numero} · {x.estado}
              </option>
            ))}
        </select>
      </label>

      {a && (
        <div className="receipt">
          <h2>Precuenta · Mesa {a.mesa_numero}</h2>
          <Status value={a.estado} />
          {a.comandas
            .flatMap((c) => c.detalles)
            .map((d) => (
              <div key={d.id} className="line">
                <span>
                  {d.cantidad} × {d.nombre}
                </span>
                <b>{money(d.cantidad * d.precio)}</b>
              </div>
            ))}
          <div className="line total">
            <b>Total</b>
            <b>{money(a.total)}</b>
          </div>
          <div className="line">
            <span>Pagado</span>
            {money(a.pagado)}
          </div>
          <div className="line">
            <b>Saldo</b>
            <b>{money(saldo)}</b>
          </div>

          {ultimoPago?.id === a.id && (
            <div className="payment-result" role="status">
              <h3>Pago registrado correctamente</h3>
              <div className="line">
                <span>Importe recibido</span>
                <b>{money(ultimoPago.monto_recibido)}</b>
              </div>
              <div className="line">
                <span>Pago aplicado</span>
                <b>{money(ultimoPago.monto_aplicado)}</b>
              </div>
              {Number(ultimoPago.vuelto) > 0 && (
                <div className="change-box">
                  <span>Vuelto a entregar</span>
                  <strong>{money(ultimoPago.vuelto)}</strong>
                </div>
              )}
              <div className="line">
                <span>Saldo después del pago</span>
                <b>{money(ultimoPago.saldo_pendiente)}</b>
              </div>
              <button className="secondary" type="button" onClick={() => setUltimoPago(null)}>
                Aceptar
              </button>
            </div>
          )}

          {canCash && pendiente && (
            <div className="payment-summary" role="status">
              <strong>Pago pendiente de confirmar</strong>
              <p>Reintenta la misma operación para recuperar su resultado sin registrar otro cobro.</p>
              <div className="line">
                <span>Importe</span>
                <b>{money(pendiente.monto)}</b>
              </div>
              <button type="button" disabled={act.busy} onClick={registrarPago}>
                {act.busy ? "Verificando..." : "Confirmar operación pendiente"}
              </button>
            </div>
          )}

          {a.estado === "OCUPADA" && (
            <button
              disabled={act.busy}
              onClick={() =>
                act.run(async () => {
                  await api.post(`atenciones/${a.id}/precuenta/`);
                  refresh();
                })
              }
            >
              Emitir precuenta
            </button>
          )}

          {a.estado === "POR_COBRAR" && (
            <>
              <button className="secondary" onClick={() => window.print()}>
                Imprimir precuenta (no fiscal)
              </button>
              <label>
                Dividir entre
                <input
                  type="number"
                  min="1"
                  max="50"
                  value={n}
                  disabled={pagoBloqueado}
                  onChange={(e) => setN(e.target.value)}
                />
              </label>
              <button
                disabled={pagoBloqueado}
                onClick={() =>
                  act.run(async () =>
                    setParts((await api.post(`atenciones/${a.id}/dividir/`, { personas: Number(n) })).data.importes),
                  )
                }
              >
                Calcular división
              </button>
              {parts.map((p, i) => (
                <button className="secondary" key={i} disabled={pagoBloqueado} onClick={() => cambiarMonto(p)}>
                  Persona {i + 1}: {money(p)}
                </button>
              ))}
              {canCash && (
                <div className="payment-form">
                  <label>
                    Método de pago
                    <select
                      value={metodo}
                      disabled={pagoBloqueado}
                      onChange={(e) => {
                        setMetodo(e.target.value);
                        setUltimoPago(null);
                      }}
                    >
                      {["EFECTIVO", "TARJETA", "YAPE", "PLIN"].map((opcion) => (
                        <option key={opcion}>{opcion}</option>
                      ))}
                    </select>
                  </label>
                  <label>
                    {metodo === "EFECTIVO" ? "Efectivo recibido" : "Importe a pagar"}
                    <input
                      type="number"
                      min="0.01"
                      step="0.01"
                      max={metodo === "EFECTIVO" ? undefined : saldo.toFixed(2)}
                      value={monto}
                      disabled={pagoBloqueado}
                      onChange={(e) => cambiarMonto(e.target.value)}
                    />
                  </label>
                  <div className="quick-cash-buttons">
                    {metodo === "EFECTIVO" && [50, 100, 200].map((valor) => (
                      <button
                        type="button" className="secondary" key={valor} disabled={pagoBloqueado}
                        onClick={() => cambiarMonto(valor.toFixed(2))}
                      >
                        S/ {valor}
                      </button>
                    ))}
                    <button
                      type="button" className="secondary" disabled={pagoBloqueado}
                      onClick={() => cambiarMonto(saldo.toFixed(2))}
                    >
                      Exacto
                    </button>
                  </div>
                  {vistaPago && !pendiente && (
                    <div className="payment-summary">
                      <div className="line">
                        <span>Pago aplicado</span>
                        <b>{money(vistaPago.aplicado)}</b>
                      </div>
                      {metodo === "EFECTIVO" && (
                        <div className="change-box">
                          <span>Vuelto a entregar</span>
                          <strong>{money(vistaPago.vuelto)}</strong>
                        </div>
                      )}
                      <div className="line">
                        <span>Saldo restante</span>
                        <b>{money(vistaPago.saldo)}</b>
                      </div>
                    </div>
                  )}
                  {monto && !vistaPago && !pendiente && (
                    <Notice error="Ingrese un importe válido. Solo el efectivo permite superar el saldo." />
                  )}
                  {!pendiente && (
                    <button type="button" disabled={act.busy || !vistaPago} onClick={registrarPago}>
                      {act.busy ? "Procesando..." : "Registrar pago"}
                    </button>
                  )}
                </div>
              )}
            </>
          )}

          {a.estado === "CERRADA" && <p>Pago completo · Mesa liberada.</p>}
        </div>
      )}
    </section>
  );
}