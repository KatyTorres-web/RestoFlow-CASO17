import { useState, useReducer, useMemo } from "react";
import { ChefHat, Plus, Minus, Receipt, Armchair, UsersRound } from "lucide-react";
import { api, money } from "../services/api";
import { usePolling } from "../hooks/usePolling";
import { Status, Notice, useAction, Food } from "../components/Common";
import { useAuth } from "../contexts/Auth";
import RestaurantFloor from "../components/mesas/RestaurantFloor";
import { Link } from "react-router-dom";
function reducer(s, a) {
  if (a.type === "clear") return {};
  if (a.type === "note")
    return { ...s, [a.id]: { ...s[a.id], observaciones: a.value } };
  const old = s[a.id] || { cantidad: 0, observaciones: "" };
  const cantidad = Math.max(0, old.cantidad + a.delta);
  const next = { ...s };
  if (cantidad) next[a.id] = { ...old, cantidad };
  else delete next[a.id];
  return next;
}
export default function Mesas() {
  const { user } = useAuth(),
    mesas = usePolling("mesas/"),
    platos = usePolling("platos/", 0);
  const [sel, setSel] = useState(null),
    [comensales, setComensales] = useState(2),
    [cart, dispatch] = useReducer(reducer, {}),
    [menu, setMenu] = useState(false),
    [category, setCategory] = useState("");
  const m = mesas.data?.find((x) => x.id === sel);
  const at = usePolling(m?.atencion ? `atenciones/${m.atencion}/` : null);
  const a = at.data;
  const act = useAction();
  const items = useMemo(
    () => Object.entries(cart).map(([id, v]) => ({ plato: Number(id), ...v })),
    [cart],
  );
  const total = items.reduce(
    (s, v) =>
      s +
      v.cantidad *
        Number(platos.data?.find((p) => p.id === v.plato)?.precio || 0),
    0,
  );
  const canOrder = ["Administrador", "Mesero"].includes(user.rol);
  const reload = () => {
    mesas.refresh();
    at.refresh();
  };
  const available = platos.data?.filter((dish) => dish.disponible) ?? [];
  const categories = [...new Set(available.map((dish) => dish.categoria_nombre).filter(Boolean))];
  const validGuests = Number.isInteger(Number(comensales)) &&
    Number(comensales) >= 1 && Number(comensales) <= m?.capacidad;

  function selectTable(table) {
    if (table.id === sel) return;
    setSel(table.id);
    setComensales(Math.min(2, table.capacidad));
    dispatch({ type: "clear" });
    setMenu(false);
    setCategory("");
  }

  return (
    <div className="room-layout">
      <RestaurantFloor tables={mesas.data} selected={sel} onSelect={selectTable} busy={act.busy} />
      <aside className="panel order" aria-label="Panel de comandas">
          <h2><Armchair size={22} /> {m ? `Mesa ${m.numero}` : "Comandas"}</h2>
          {m && (
            <div className="order-meta">
              <span><UsersRound size={16} /> Capacidad: {m.capacidad}</span>
              <Status value={m.estado} />
            </div>
          )}
          <Notice error={act.error || mesas.error || at.error} />
          {m?.estado === "LIBRE" && canOrder && (
            <>
              <label>
                Comensales
                <input
                  type="number"
                  min="1"
                  max={m.capacidad}
                  value={comensales}
                  onChange={(e) => setComensales(e.target.value)}
                />
              </label>
              <button
                disabled={act.busy || !validGuests}
                onClick={() =>
                  act.run(async () => {
                    await api.post(`mesas/${m.id}/abrir/`, {
                      comensales: Number(comensales),
                    });
                    reload();
                    setMenu(true);
                  })
                }
              >
                Abrir mesa
              </button>
              <small>Debe existir un turno abierto en Caja.</small>
            </>
          )}
          {a && (
            <>
              <p>
                {a.comensales} comensales
              </p>
              <h3>Consumo de la mesa</h3>
              {a.comandas.length === 0 && <p className="muted">Todavía no hay platos enviados.</p>}
              {a.comandas
                .flatMap((c) => c.detalles)
                .map((d) => (
                  <div className="line order-line" key={d.id}>
                    <span>
                      {d.cantidad} × {d.nombre}
                      <small>
                        <Status value={d.estado} />
                        {d.observaciones && <span className="order-note">{d.observaciones}</span>}
                      </small>
                    </span>
                    <b>{money(d.precio * d.cantidad)}</b>
                  </div>
                ))}
              <div className="line total">
                <b>Total consumo</b>
                <b>{money(a.total)}</b>
              </div>
              {a.estado === "OCUPADA" && canOrder && (
                <button aria-expanded={menu} onClick={() => setMenu(!menu)}>
                  <Plus size={18} /> {menu ? "Ocultar catálogo" : "Agregar platos"}
                </button>
              )}
              {a.estado === "OCUPADA" && (
                <button
                  className="secondary"
                  disabled={act.busy}
                  onClick={() =>
                    act.run(async () => {
                      await api.post(`atenciones/${a.id}/precuenta/`);
                      reload();
                    })
                  }
                >
                  <Receipt size={18} /> Emitir precuenta
                </button>
              )}
              {a.estado === "POR_COBRAR" && (
                <Link className="button" to={`/caja?atencion=${a.id}`}>
                  Ver precuenta
                </Link>
              )}
            </>
          )}
          {!m && (
            <div className="order-empty">
              <Armchair size={38} strokeWidth={1.25} aria-hidden="true" />
              <h3>Selecciona una mesa</h3>
              <p>Abre una mesa o consulta su consumo desde el salón.</p>
            </div>
          )}
          {m?.atencion && !a && !at.error && <p role="status">Consultando consumo…</p>}
          {menu && a?.estado === "OCUPADA" && canOrder && (
            <section className="menu" aria-labelledby="menu-title">
              <h3 id="menu-title">Catálogo de platos</h3>
              <Notice error={platos.error} />
              {!platos.data && !platos.error && <p role="status">Consultando platos…</p>}
              {platos.data && !available.length && <p>No hay platos disponibles.</p>}
              {categories.length > 1 && (
                <label>Categoría
                  <select value={category} onChange={(event) => setCategory(event.target.value)}>
                    <option value="">Todas las categorías</option>
                    {categories.map((name) => <option key={name}>{name}</option>)}
                  </select>
                </label>
              )}
              <div className="menu-grid">
                {available.filter((dish) => !category || dish.categoria_nombre === category).map((p) => (
                <article className="dish" key={p.id}>
                  <Food dish={p} />
                  <div className="dish-info">
                    <h4>{p.nombre}</h4>
                    <small>{p.categoria_nombre}</small>
                    <b>{money(p.precio)}</b>
                  </div>
                  <div className="quantity">
                    <button
                      className="secondary"
                      aria-label={`Quitar una unidad de ${p.nombre}`}
                      disabled={act.busy || !cart[p.id]}
                      onClick={() => dispatch({ id: p.id, delta: -1 })}
                    >
                      <Minus size={16} />
                    </button>
                    <span>{cart[p.id]?.cantidad || 0}</span>
                    <button aria-label={`Añadir una unidad de ${p.nombre}`} disabled={act.busy}
                      onClick={() => dispatch({ id: p.id, delta: 1 })}>
                      <Plus size={16} />
                    </button>
                  </div>
                  {cart[p.id] && (
                    <input
                      className="dish-note"
                      aria-label={`Observaciones para ${p.nombre}`}
                      disabled={act.busy}
                      placeholder="Observaciones"
                      maxLength={250}
                      value={cart[p.id].observaciones}
                      onChange={(e) =>
                        dispatch({
                          type: "note",
                          id: p.id,
                          value: e.target.value,
                        })
                      }
                    />
                  )}
                </article>
              ))}
          </div>
          <div className="menu-footer">
            <Notice error={act.error} />
            <div className="line total"><b>Nuevo pedido</b><b>{money(total)}</b></div>
            <button
              disabled={!items.length || act.busy}
              onClick={() =>
                act.run(async () => {
                  await api.post(`atenciones/${a.id}/enviar/`, { items });
                  dispatch({ type: "clear" });
                  setMenu(false);
                  reload();
                })
              }
            >
              <ChefHat size={20} /> Enviar a cocina
            </button>
          </div>
            </section>
          )}
      </aside>
    </div>
  );
}
