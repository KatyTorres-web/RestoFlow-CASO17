import { useId } from "react";

export function TableLampSVG() {
  const shade = useId();
  const glow = useId();

  return (
    <g>
      <defs>
        <linearGradient id={shade} x2="1" y2="1">
          <stop stopColor="#fffceb" />
          <stop offset=".52" stopColor="#ffe1a0" />
          <stop offset="1" stopColor="#ce863e" />
        </linearGradient>
        <radialGradient id={glow}>
          <stop stopColor="#ffd477" stopOpacity=".65" />
          <stop offset="1" stopColor="#ffd477" stopOpacity="0" />
        </radialGradient>
      </defs>
      <ellipse cy="-5" rx="27" ry="20" fill={`url(#${glow})`} />
      <ellipse cy="3" rx="8" ry="3" fill="#693916" />
      <ellipse cy="2" rx="6.8" ry="1.7" fill="#bd7e3a" />
      <path d="M0 2v-16" stroke="#864b25" strokeWidth="2.6" />
      <path d="M-11-12l4.7-14.5q6.3-2 12.6 0L11-12q-11 5-22 0Z"
        fill={`url(#${shade})`} stroke="#bd8248" strokeWidth="1" />
      <ellipse cy="-12" rx="10.5" ry="2.4" fill="#fff1c7" />
    </g>
  );
}

export function PendantLampSVG() {
  const glow = useId();
  const copper = useId();
  return (
    <svg viewBox="0 0 160 108" aria-hidden="true">
      <defs>
        <radialGradient id={glow}>
          <stop stopColor="#ffe3a0" stopOpacity=".85" />
          <stop offset="1" stopColor="#ffe3a0" stopOpacity="0" />
        </radialGradient>
        <linearGradient id={copper} x2="0" y2="1">
          <stop stopColor="#482410" />
          <stop offset="1" stopColor="#bd793c" />
        </linearGradient>
      </defs>
      <ellipse cx="80" cy="59" rx="79" ry="48" fill={`url(#${glow})`} />
      <path d="M80 0v25" stroke="#56311d" strokeWidth="3" />
      <path d="M52 48q7-21 28-24 21 3 28 24Z" fill={`url(#${copper})`} />
      <ellipse cx="80" cy="48" rx="28" ry="5" fill="#ffe6a0" />
      <ellipse cx="80" cy="49" rx="14" ry="3" fill="#fff6d9" />
    </svg>
  );
}

const leaves = [
  [45, 83, -53, 1.1], [53, 63, -26, 1.1], [61, 76, 37, 1.2],
  [57, 57, 13, 1.2], [42, 99, -69, 1], [65, 96, 62, 1.04],
  [57, 107, -23, .84], [70, 83, 74, .84],
];

export function PlantDecorSVG({ className }) {
  const leaf = useId();
  const pot = useId();
  return (
    <svg className={className} viewBox="0 0 120 160" aria-hidden="true">
      <defs>
        <linearGradient id={leaf} x2="1" y2="1">
          <stop stopColor="#9b9b51" />
          <stop offset=".52" stopColor="#536334" />
          <stop offset="1" stopColor="#303e24" />
        </linearGradient>
        <linearGradient id={pot}>
          <stop stopColor="#6d3824" />
          <stop offset=".42" stopColor="#c78455" />
          <stop offset="1" stopColor="#834529" />
        </linearGradient>
      </defs>
      <ellipse cx="62" cy="149" rx="34" ry="7" fill="#65381e" opacity=".21" />
      {leaves.map(([x, y, angle, scale]) => (
        <g key={x + "," + y}>
          <path d={`M60 128Q60 107 ${x} ${y}`} stroke="#586034" strokeWidth="2" fill="none" />
          <g transform={`translate(${x} ${y}) rotate(${angle}) scale(${scale})`}>
            <path d="M0 5Q-22-12 0-42Q16-20 0 5Z" fill={`url(#${leaf})`} />
            <path d="M0 3Q-4-13 0-34" stroke="#c3c174" opacity=".5" fill="none" />
          </g>
        </g>
      ))}
      <path d="M39 120h42l-6 23q-15 10-30 0Z" fill={`url(#${pot})`} />
      <ellipse cx="60" cy="120" rx="22" ry="6" fill="#9f6040" />
      <ellipse cx="60" cy="119" rx="17" ry="3" fill="#4b3523" />
    </svg>
  );
}

export function BotanicalOrnamentSVG({ className }) {
  return (
    <svg className={className} viewBox="0 0 160 52" aria-hidden="true">
      <g fill="none" stroke="currentColor" strokeLinecap="round">
        <path d="M15 15Q39 37 80 32Q121 37 145 15M68 30q12-18 24 0M74 36l6 5 6-5" />
        {[25, 40, 55, 105, 120, 135].map((x) => (
          <path key={x} d={`M${x} 26q-12-1-14-12 12 2 14 12Zm0 0q8-10 13-7-2 9-13 7Z`} />
        ))}
      </g>
    </svg>
  );
}

export function RestaurantLogo({ className = "" }) {
  return (
    <div className={`brand ${className}`}>
      <svg viewBox="0 0 52 42" aria-hidden="true" className="brand-hat">
        <path d="M16 35v-11C5 24 5 10 16 11c3-12 17-12 21 0 11-1 11 13 0 13v11Z"
          fill="none" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" />
        <path d="M17 30h19M23 23l-2-5m8 5 2-5" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
      </svg>
      <span>RestoFlow</span>
      <BotanicalOrnamentSVG className="brand-ornament" />
    </div>
  );
}
