import { useId } from "react";
import { Status } from "../Common";
import { TableLampSVG } from "./RestaurantDecor";

function WoodenChairSVG({ x, y, scale, turn, layer }) {
  const cushion = useId();
  const tucked = layer === "tucked";

  return (
    <g data-chair="" transform={`translate(${x} ${y}) scale(${scale}) skewY(${turn})`}>
      <defs>
        <linearGradient id={cushion} x2="0" y2="1">
          <stop stopColor="#ffe6bd" />
          <stop offset="1" stopColor="#be8856" />
        </linearGradient>
      </defs>
      <path d="M-12 5l-6 25m29-25 6 25M-6 1l-2 21M7 1l2 20"
        fill="none" stroke="#4c2816" strokeWidth="3.2" strokeLinecap="round" />
      <path d="M-12 9l-4 18m27-18 4 18" stroke="#b9814f" strokeWidth="1" fill="none" />
      <path d="M-16 1q13-9 32 0v5q-16 12-32 1Z" fill="#643716" />
      <ellipse cy="1" rx="16" ry="7" fill={`url(#${cushion})`} stroke="#86502a" />
      <g transform={tucked ? "translate(0 6) scale(1 .56)" : undefined}>
        <path d="M-11 8C-11-5-23-17-17-31c4-10 29-10 34 0 6 13-6 25-6 39"
          fill="none" stroke="#4e2814" strokeWidth="4.5" strokeLinecap="round" />
        <path d="M-11 2c-2-11-11-24-4-32 5-7 24-7 29 0 7 8-2 21-4 32"
          fill="none" stroke="#cc925c" strokeWidth="1.4" strokeLinecap="round" />
        <path d="M-8-8q-11-14-4-20 12-6 24 0 7 6-4 20-8 5-16 0Z"
          fill={`url(#${cushion})`} stroke="#8c5834" strokeWidth="1.4" />
        <path d="M-9-26q9-4 18 0" fill="none" stroke="#fff1d0" opacity=".7" />
      </g>
    </g>
  );
}

function chairPositions(capacity) {
  if (capacity === 4) {
    return [
      { x: 110, y: 50, scale: 1.08, turn: 0, layer: "back" },
      { x: 57, y: 99, scale: .94, turn: 18, layer: "side" },
      { x: 163, y: 99, scale: .94, turn: -18, layer: "side" },
      { x: 110, y: 112, scale: .75, turn: 0, layer: "tucked" },
    ];
  }

  return Array.from({ length: capacity }, (_, index) => {
    const angle = 2 * Math.PI * index / capacity - Math.PI / 2;
    const depth = Math.sin(angle);
    return {
      x: 110 + 61 * Math.cos(angle),
      y: 82 + 31 * depth,
      scale: Math.min(1, 6 / capacity) * (depth < 0 ? .92 : .98),
      turn: -18 * Math.cos(angle),
      layer: depth < -.22 ? "back" : "side",
    };
  }).sort((left, right) => left.y - right.y);
}

export default function RestaurantTableSVG({ numero, capacidad, estado, selected, onClick, disabled }) {
  const wood = useId();
  const apron = useId();
  const shadow = useId();
  const surface = useId();
  const chairs = chairPositions(capacidad);
  const renderChair = (chair, index) => <WoodenChairSVG key={index} {...chair} />;

  return (
    <button type="button" className={selected ? "table selected" : "table"}
      aria-pressed={selected} onClick={onClick} disabled={disabled}>
      <svg className="table-art" viewBox="24 4 172 133" aria-hidden="true">
        <defs>
          <linearGradient id={wood} x1="0" y1="0" x2=".8" y2="1">
            <stop stopColor="#d49b60" /><stop offset=".52" stopColor="#a66a39" />
            <stop offset="1" stopColor="#75401f" />
          </linearGradient>
          <linearGradient id={apron}>
            <stop stopColor="#68361a" /><stop offset=".44" stopColor="#a26333" />
            <stop offset="1" stopColor="#532b16" />
          </linearGradient>
          <radialGradient id={shadow}>
            <stop stopColor="#563117" stopOpacity=".39" />
            <stop offset="1" stopColor="#563117" stopOpacity="0" />
          </radialGradient>
          <clipPath id={surface}><ellipse cx="110" cy="72" rx="53" ry="24" /></clipPath>
        </defs>
        <ellipse cx="110" cy="124" rx="85" ry="16" fill={`url(#${shadow})`} />
        {chairs.filter((chair) => chair.layer === "back").map(renderChair)}
        <path d="M103 88h14l-1 21q1 7 11 10v4q-17 7-34 0v-4q10-3 11-10Z"
          fill={`url(#${apron})`} stroke="#4c2917" strokeWidth="1.5" />
        <path d="M111 98v13q0 6 8 9" fill="none" stroke="#ce9257" strokeWidth="1.7" />
        {chairs.filter((chair) => chair.layer === "tucked").map(renderChair)}
        <path d="M57 72h106v9c0 13-24 24-53 24S57 94 57 81Z"
          fill={`url(#${apron})`} stroke="#5c3019" strokeWidth="1.2" />
        <ellipse cx="110" cy="72" rx="53" ry="24" fill={`url(#${wood})`} stroke="#824a25" strokeWidth="1.5" />
        <g clipPath={`url(#${surface})`} fill="none">
          <path d="M48 58q36 8 66-2t65 1M44 68q34 10 71-2t63 3M40 84q42 6 74-5t63 2M54 92q32 2 60-7t58 3"
            stroke="#713e20" opacity=".29" />
          <path d="M50 62q35 8 64-1t60 2M50 77q40 7 65-4t65 2M66 95q22 0 49-7t43 0"
            stroke="#ffdda4" opacity=".42" />
        </g>
        <ellipse cx="110" cy="72" rx="50" ry="21" fill="none" stroke="#ffd098" opacity=".53" />
        <g transform="translate(110 71) scale(1.12)"><TableLampSVG /></g>
        {chairs.filter((chair) => chair.layer === "side").map(renderChair)}
      </svg>
      <strong>Mesa {numero}</strong>
      <Status value={estado} />
    </button>
  );
}
