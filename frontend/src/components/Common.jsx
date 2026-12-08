import { useRef, useState } from "react";

import FoodIllustration from "./FoodIllustration";
import { errorText } from "../services/api";

export const labels = {
  LIBRE: "Libre",
  OCUPADA: "Ocupada",
  POR_COBRAR: "Por cobrar",
  PENDIENTE: "Pendiente",
  PREPARACION: "En preparación",
  LISTO: "Listo",
  CERRADA: "Cerrada",
  CANCELADA: "Cancelada",
};

export function Status({ value }) {
  return <span className={"status " + value}>{labels[value] || value}</span>;
}

export function useAction() {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const ejecutando = useRef(false);

  async function run(fn) {
    if (ejecutando.current) return;
    ejecutando.current = true;
    setBusy(true);
    setError("");

    try {
      return await fn();
    } catch (e) {
      setError(errorText(e));
    } finally {
      ejecutando.current = false;
      setBusy(false);
    }
  }

  return { error, busy, run };
}

export function Notice({ error }) {
  return error ? <p className="error" role="alert">{error}</p> : null;
}

export function Food({ dish }) {
  return <FoodIllustration dish={dish} />;
}
