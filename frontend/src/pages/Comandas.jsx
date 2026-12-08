import { useMemo, useState } from "react";
import { ClipboardList, Clock3, CircleCheck, Eye } from "lucide-react";
import { Notice, Status, labels } from "../components/Common";
import { usePolling } from "../hooks/usePolling";
import { money } from "../services/api";

const states = ["PENDIENTE", "PREPARACION", "LISTO"];
const dateTime = new Intl.DateTimeFormat("es-PE", { dateStyle: "short", timeStyle: "short", timeZone: "America/Lima" });

function summarizeOrder(order, attention) {
  const { detalles } = order;
  let quantity = 0;
  let cents = 0;
  for (const dish of detalles) {
    quantity += dish.cantidad;
    cents += subtotal(dish);
  }
  const state = detalles.every((dish) => dish.estado === "PENDIENTE")
    ? "PENDIENTE"
    : detalles.every((dish) => dish.estado === "LISTO") ? "LISTO" : "PREPARACION";

  return { ...order, table: attention.mesa, tableNumber: attention.mesa_numero, shift: attention.turno, quantity, cents, state };
}

function subtotal(dish) {
  return Math.round(Number(dish.precio) * 100) * dish.cantidad;
}

function OrderDetail({ order }) {
  return (
    <div className="history-detail" id={`order-detail-${order.id}`}>
      <h3>Detalle de comanda #{order.id}</h3>
      <p>Mesa {order.tableNumber} · {dateTime.format(new Date(order.creada))}</p>
      {order.detalles.map((dish) => (
        <div className="history-dish" key={dish.id}>
          <div>
            <strong>{dish.nombre}</strong>
            <p>{dish.observaciones || "Sin observaciones"}</p>
          </div>
          <span>{dish.cantidad} × {money(dish.precio)}</span>
          <Status value={dish.estado} />
          <strong>{money(subtotal(dish) / 100)}</strong>
        </div>
      ))}
      <div className="line total"><strong>Importe total</strong><strong>{money(order.cents / 100)}</strong></div>
    </div>
  );
}

export default function Comandas() {
  const history = usePolling("atenciones/");
  const shifts = usePolling("turnos/");
  const [table, setTable] = useState("");
  const [shift, setShift] = useState("");
  const [state, setState] = useState("");
  const [search, setSearch] = useState("");
  const [sort, setSort] = useState("newest");
  const [expanded, setExpanded] = useState(null);

  const orders = useMemo(() => (history.data ?? []).flatMap(
    (attention) => attention.comandas.map((order) => summarizeOrder(order, attention)),
  ), [history.data]);
  const tables = [...new Map(orders.map((order) => [order.table, order.tableNumber]))]
    .sort((left, right) => left[1] - right[1]);
  const currentShift = shifts.data?.find((item) => item.activo)?.id;
  const shiftId = shift || String(currentShift ?? "");
  const term = search.trim().replace(/^#\s*/, "");
  const filtered = orders.filter((order) => (
    (shiftId === "all" || String(order.shift) === shiftId) &&
    (!table || String(order.table) === table) &&
    (!state || order.state === state) &&
    (!term || String(order.id).includes(term))
  ));
  const finished = filtered.filter((order) => order.state === "LISTO").length;
  const direction = sort === "newest" ? -1 : 1;
  filtered.sort((left, right) => direction * (
    Date.parse(left.creada) - Date.parse(right.creada) || left.id - right.id
  ));

  return (
    <section className="panel operational-panel history-panel">
      <h1>Comandas</h1>
      <Notice error={history.error || shifts.error} />
      <div className="stats history-stats">
        <article><ClipboardList size={20} aria-hidden="true" /> {shiftId === "all" ? "Comandas registradas" : "Comandas del turno"}<strong>{filtered.length}</strong></article>
        <article><Clock3 size={20} aria-hidden="true" /> En proceso<strong>{filtered.length - finished}</strong></article>
        <article><CircleCheck size={20} aria-hidden="true" /> Completadas<strong>{finished}</strong></article>
      </div>
      <div className="history-filters">
        <label>Turno
          <select value={shift} onChange={(event) => setShift(event.target.value)}>
            <option value="">Turno activo{currentShift ? ` #${currentShift}` : ""}</option>
            <option value="all">Todos los turnos</option>
            {shifts.data?.map((item) => (
              <option key={item.id} value={item.id}>#{item.id} · {dateTime.format(new Date(item.apertura))}</option>
            ))}
          </select>
        </label>
        <label>Mesa
          <select value={table} onChange={(event) => setTable(event.target.value)}>
            <option value="">Todas las mesas</option>
            {tables.map(([id, number]) => <option key={id} value={id}>Mesa {number}</option>)}
          </select>
        </label>
        <label>Estado
          <select value={state} onChange={(event) => setState(event.target.value)}>
            <option value="">Todos los estados</option>
            {states.map((value) => <option key={value} value={value}>{labels[value]}</option>)}
          </select>
        </label>
        <label>Número de comanda
          <input type="search" inputMode="numeric" value={search} onChange={(event) => setSearch(event.target.value)} />
        </label>
        <label>Orden
          <select value={sort} onChange={(event) => setSort(event.target.value)}>
            <option value="newest">Más recientes primero</option>
            <option value="oldest">Más antiguas primero</option>
          </select>
        </label>
      </div>
      {!history.data && !history.error && <p role="status">Consultando comandas…</p>}
      {history.data && shifts.data && !filtered.length && <p className="history-empty">
        {shiftId ? "No hay comandas para los filtros seleccionados." : "No hay un turno activo. Selecciona un turno o consulta todos los turnos."}
      </p>}
      <ul className="history-list">
        {filtered.map((order) => (
          <li className="history-order" key={order.id}>
            <div className="history-summary">
              <div><h2>Comanda #{order.id}</h2><small>Mesa {order.tableNumber} · Turno #{order.shift}</small></div>
              <time dateTime={order.creada}>{dateTime.format(new Date(order.creada))}</time>
              <span>{order.quantity} {order.quantity === 1 ? "plato" : "platos"}</span>
              <strong>{money(order.cents / 100)}</strong>
              <Status value={order.state} />
              <button className="secondary" type="button" aria-expanded={expanded === order.id}
                aria-controls={expanded === order.id ? `order-detail-${order.id}` : undefined}
                aria-label={`${expanded === order.id ? "Cerrar" : "Ver"} detalle de comanda #${order.id}`}
                onClick={() => setExpanded(expanded === order.id ? null : order.id)}>
                <Eye size={16} aria-hidden="true" /> {expanded === order.id ? "Cerrar detalle" : "Ver detalle"}
              </button>
            </div>
            {expanded === order.id && <OrderDetail order={order} />}
          </li>
        ))}
      </ul>
    </section>
  );
}
