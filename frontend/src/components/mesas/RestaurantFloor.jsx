import { Status } from "../Common";
import { PendantLampSVG, PlantDecorSVG } from "./RestaurantDecor";
import RestaurantTableSVG from "./RestaurantTableSVG";

export default function RestaurantFloor({ tables, selected, onSelect, busy }) {
  const active = tables?.filter((table) => table.activa);
  return (
    <section className="room" aria-labelledby="salon-title">
      <div className="lamps" aria-hidden="true">
        <PendantLampSVG /><PendantLampSVG /><PendantLampSVG />
      </div>
      <PlantDecorSVG className="room-plant room-plant-left" />
      <PlantDecorSVG className="room-plant room-plant-right" />
      <header className="room-head">
        <h1 id="salon-title">Salón Principal</h1>
        <div className="legend" aria-label="Estados de mesa">
          <Status value="LIBRE" />
          <Status value="OCUPADA" />
          <Status value="POR_COBRAR" />
        </div>
      </header>
      <div className="tables">
        {active?.map((table) => (
          <RestaurantTableSVG key={table.id} {...table} selected={selected === table.id}
            onClick={() => onSelect(table)} disabled={busy} />
        ))}
      </div>
      {active?.length === 0 && <p className="room-message">No hay mesas activas.</p>}
    </section>
  );
}
