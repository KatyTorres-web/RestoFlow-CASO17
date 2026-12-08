import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { X, CheckCircle2 } from "lucide-react";
import { usePolling } from "../hooks/usePolling";
import { api, money } from "../services/api";
import { Notice, useAction, Status } from "../components/Common";
import { useAuth } from "../contexts/Auth";

export default function Caja() {
  const [params, setParams] = useSearchParams(),
    turnos = usePolling("turnos/"),
    atenciones = usePolling("atenciones/"),
    at = usePolling(params.get("atencion") ? `atenciones/${params.get("atencion")}/` : null),
    act = useAction(),
    { user } = useAuth();
  const [initial, setInitial] = useState("0"),
    [n, setN] = useState(2),
    [parts, setParts] = useState([]),
    [monto, setMonto] = useState(""),
    [metodo, setMetodo] = useState("EFECTIVO"),
    [closed, setClosed] = useState(null),
    [ultimoPago, setUltimoPago] = useState(null);
  const t = turnos.data?.find((x) => x.activo),
    a = at.data,
    canCash = ["Administrador", "Cajero"].includes(user.rol);
  const saldo = Number(a?.total || 0) - Number(a?.pagado || 0);
  const refresh = () => {
    turnos.refresh();
    atenciones.refresh();
    at.refresh();
  };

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
          value={params.get("atencion") || ""}
          onChange={(e) => {
            setParams(e.target.value ? { atencion: e.target.value } : {});
            setParts([]);
            setMonto("");
          }}
        >
          <option value="">Selecciona una mesa</option>
          {atenciones.data
            ?.filter((x) => x.estado !== "CERRADA" || String(x.id) === params.get("atencion"))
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

          {ultimoPago?.id === a.id && Number(ultimoPago.vuelto) > 0 && (
            <div role="status">
              <div className="line">
                <span>Efectivo recibido</span>
                <b>{money(ultimoPago.monto_recibido)}</b>
              </div>
              <div className="line total">
                <b>Vuelto a devolver</b>
                <b>{money(ultimoPago.vuelto)}</b>
              </div>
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
                  onChange={(e) => setN(e.target.value)}
                />
              </label>
              <button
                disabled={act.busy}
                onClick={() =>
                  act.run(async () =>
                    setParts((await api.post(`atenciones/${a.id}/dividir/`, { personas: Number(n) })).data.importes),
                  )
                }
              >
                Calcular división
              </button>
              {parts.map((p, i) => (
                <button className="secondary" key={i} onClick={() => setMonto(p)}>
                  Persona {i + 1}: {money(p)}
                </button>
              ))}
              {canCash && (
                <>
                  <label>
                    Importe a pagar
                    <input
                      type="number"
                      min="0.01"
                      step="0.01"
                      max={metodo === "EFECTIVO" ? undefined : saldo.toFixed(2)}
                      value={monto}
                      onChange={(e) => setMonto(e.target.value)}
                    />
                  </label>
                  <button className="secondary" onClick={() => setMonto(saldo.toFixed(2))}>
                    Usar saldo completo
                  </button>
                  <label>
                    Método
                    <select value={metodo} onChange={(e) => setMetodo(e.target.value)}>
                      {["EFECTIVO", "TARJETA", "YAPE", "PLIN"].map((x) => (
                        <option key={x}>{x}</option>
                      ))}
                    </select>
                  </label>
                  <button
                    disabled={act.busy || !monto}
                    onClick={() =>
                      act.run(async () => {
                        const { data } = await api.post(`atenciones/${a.id}/pagar/`, { monto, metodo });
                        setUltimoPago(data);
                        setMonto("");
                        setParts([]);
                        refresh();
                      })
                    }
                  >
                    Registrar pago
                  </button>
                </>
              )}
            </>
          )}

          {a.estado === "CERRADA" && <p>Pago completo · Mesa liberada.</p>}
        </div>
      )}
    </section>
  );
}