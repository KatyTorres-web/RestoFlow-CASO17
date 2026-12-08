import { useEffect, useState } from "react";
import { CircleAlert, Eye, EyeOff, Lock } from "lucide-react";
import { Navigate } from "react-router-dom";

import { useAction } from "../components/Common";
import { PlantDecorSVG, RestaurantLogo } from "../components/mesas/RestaurantDecor";
import { useAuth } from "../contexts/Auth";

const storageKey = "login_bloqueos";
const normalizeUsername = (name) => name.trim().toLowerCase();

function readLockouts() {
  try {
    const stored = JSON.parse(sessionStorage.getItem(storageKey));
    return Object.fromEntries(
      Object.entries(stored ?? {}).filter(([, expires]) => Number.isFinite(expires) && expires > Date.now()),
    );
  } catch {
    return {};
  }
}

export default function Login() {
  const { user, login } = useAuth();
  const [bloqueos, setBloqueos] = useState(readLockouts);
  const [name, setName] = useState(() => Object.keys(bloqueos).at(-1) ?? "");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [ahora, setAhora] = useState(Date.now);
  const [loginError, setLoginError] = useState("");
  const action = useAction();

  const usuarioNormalizado = normalizeUsername(name);
  const bloqueadoHasta = Object.hasOwn(bloqueos, usuarioNormalizado) ? bloqueos[usuarioNormalizado] : 0;
  const segundos = Math.max(0, Math.ceil((bloqueadoHasta - ahora) / 1000));
  const bloqueado = segundos > 0;

  useEffect(() => {
    if (!bloqueado) return;
    const timer = setInterval(() => setAhora(Date.now()), 1000);
    return () => clearInterval(timer);
  }, [bloqueado]);

  useEffect(() => {
    sessionStorage.setItem(storageKey, JSON.stringify(bloqueos));
  }, [bloqueos]);

  if (user && sessionStorage.getItem("access")) {
    const destination = user.rol === "Cocinero" ? "/cocina" : user.rol === "Cajero" ? "/caja" : "/mesas";
    return <Navigate to={destination} replace />;
  }

  function submit(event) {
    event.preventDefault();
    if (bloqueadoHasta > Date.now() || action.busy) return;

    setShowPassword(false);
    setLoginError("");
    action.run(async () => {
      try {
        await login(name, password);
      } catch (error) {
        const status = error.response?.status;
        if (status !== 429) {
          if (status === 401) {
            setLoginError("Revisa tu usuario y contraseña e inténtalo de nuevo.");
          } else if (!error.response) {
            setLoginError("Comprueba tu conexión e inténtalo de nuevo.");
          } else {
            setLoginError("El acceso no se pudo completar. Inténtalo de nuevo en unos momentos.");
          }
          return;
        }

        const retryAfter = Number(error.response.headers?.["retry-after"]);
        const espera = Number.isFinite(retryAfter) && retryAfter > 0 ? retryAfter : 60;
        const timestamp = Date.now();
        setAhora(timestamp);
        setBloqueos((previous) => ({
          ...previous,
          [usuarioNormalizado]: timestamp + espera * 1000,
        }));
        setPassword("");
      }
    });
  }

  const contador = [
    Math.floor(segundos / 60),
    segundos % 60,
  ].map((value) => String(value).padStart(2, "0")).join(":");

  return (
    <main className="login">
      <PlantDecorSVG className="login-plant login-plant-left" />
      <PlantDecorSVG className="login-plant login-plant-right" />
      <form className="panel login-card" onSubmit={submit}>
        <RestaurantLogo />
        <h1>Iniciar sesión</h1>
        <label>
          Usuario
          <input
            required
            autoComplete="username"
            value={name}
            disabled={action.busy}
            onChange={(event) => {
              setAhora(Date.now());
              setName(event.target.value);
              setLoginError("");
            }}
          />
        </label>
        <label htmlFor="login-password">Contraseña</label>
        <div className="login-password">
          <input
            id="login-password"
            required
            type={showPassword ? "text" : "password"}
            autoComplete="current-password"
            value={password}
            disabled={action.busy || bloqueado}
            onChange={(event) => {
              setPassword(event.target.value);
              setLoginError("");
            }}
          />
          <button
            className="password-toggle"
            type="button"
            disabled={action.busy || bloqueado}
            aria-controls="login-password"
            aria-label={showPassword ? "Ocultar contraseña" : "Mostrar contraseña"}
            onClick={() => setShowPassword((visible) => !visible)}
          >
            {showPassword ? <EyeOff size={20} aria-hidden="true" /> : <Eye size={20} aria-hidden="true" />}
          </button>
        </div>
        {bloqueado ? (
          <div className="login-lockout" role="status">
            <Lock size={24} aria-hidden="true" />
            <strong>Acceso bloqueado temporalmente</strong>
            <span className="login-countdown" aria-live="off">{contador}</span>
            <small>Demasiados intentos. Vuelve a intentarlo cuando termine la espera.</small>
          </div>
        ) : loginError && (
          <div className="login-feedback" role="alert">
            <span className="login-feedback-icon" aria-hidden="true"><CircleAlert size={18} /></span>
            <div>
              <strong>No pudimos iniciar sesión</strong>
              <p>{loginError}</p>
            </div>
          </div>
        )}
        <button className="login-submit" type="submit" disabled={action.busy || bloqueado}>
          {bloqueado ? `Espera ${segundos} segundos` : action.busy ? "Ingresando..." : "Ingresar"}
        </button>
      </form>
    </main>
  );
}
