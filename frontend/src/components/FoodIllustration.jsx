import { useId } from "react";

export default function FoodIllustration({ dish }) {
  const shade = useId();
  const drink = dish.imagen === "chicha" || dish.categoria_nombre?.toLowerCase() === "bebidas";
  const sauced = dish.imagen === "aji";
  return (
    <svg className="food" viewBox="0 0 66 56" aria-hidden="true">
      <defs>
        <linearGradient id={shade} x2="1" y2="1">
          <stop stopColor={drink ? "#ae5670" : "#fffdf2"} />
          <stop offset="1" stopColor={drink ? "#542034" : "#c79562"} />
        </linearGradient>
      </defs>
      <ellipse cx="33" cy="47" rx={drink ? 15 : 28} ry="5" fill="#59351e" opacity=".17" />
      {drink ? (
        <>
          <path d="M20 9h26l-4 36q-9 5-18 0Z" fill={`url(#${shade})`} stroke="#754223" />
          <ellipse cx="33" cy="10" rx="13" ry="4" fill="#72334c" stroke="#efbbad" />
          <path d="M26 17l2 23M38 11l6-10" stroke="#ffcfab" strokeWidth="2" strokeLinecap="round" />
        </>
      ) : (
        <>
          <ellipse cx="33" cy="31" rx="29" ry="17" fill={`url(#${shade})`} stroke="#b67d50" />
          <ellipse cx="33" cy="29" rx="24" ry="12" fill="#fff0d4" stroke="#e5c197" />
          <path d="M15 29q0-10 8-11 11 0 11 11-9 5-19 0Z" fill="#fff9e6" stroke="#ddc7a0" />
          <path d="M28 33q3-8 11-9 10-1 13 6 0 5-10 7-10 1-14-4Z"
            fill={sauced ? "#dea746" : "#98512c"} />
          <path d={sauced ? "M34 30l7 4m4-7 3 5" : "M33 31l8 3m2-6 6 3m-8-7 5-3"}
            stroke={sauced ? "#f5d682" : "#da8952"} strokeWidth="2.5" strokeLinecap="round" />
          <path d="M36 25q1-5 7-5-1 5-7 5Z" fill="#698147" />
        </>
      )}
    </svg>
  );
}
