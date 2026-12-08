import { useState } from "react";
import { Eye, EyeOff } from "lucide-react";
import { Navigate } from "react-router-dom";
import { Notice, useAction } from "../components/Common";
import { PlantDecorSVG, RestaurantLogo } from "../components/mesas/RestaurantDecor";
import { useAuth } from "../contexts/Auth";

export default function Login() {
  const { user, login } = useAuth();
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const action = useAction();

  if (user && sessionStorage.getItem("access")) {
    const destination = user.rol === "Cocinero" ? "/cocina" : user.rol === "Cajero" ? "/caja" : "/mesas";
    return <Navigate to={destination} replace />;
  }

  function submit(event) {
    event.preventDefault();
    setShowPassword(false);
    action.run(() => login(name, password));
  }

  return (
    <main className="login">
      <PlantDecorSVG className="login-plant login-plant-left" />
      <PlantDecorSVG className="login-plant login-plant-right" />
      <form className="panel login-card" onSubmit={submit}>
        <RestaurantLogo />
        <h1>Iniciar sesión</h1>
        <label>
          Usuario
          <input required autoComplete="username" value={name} onChange={(event) => setName(event.target.value)} />
        </label>
        <label htmlFor="login-password">Contraseña</label>
        <div className="login-password">
          <input
            id="login-password"
            required
            type={showPassword ? "text" : "password"}
            autoComplete="current-password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
          <button
            className="password-toggle"
            type="button"
            aria-controls="login-password"
            aria-label={showPassword ? "Ocultar contraseña" : "Mostrar contraseña"}
            onClick={() => setShowPassword((visible) => !visible)}
          >
            {showPassword ? <EyeOff size={20} aria-hidden="true" /> : <Eye size={20} aria-hidden="true" />}
          </button>
        </div>
        <Notice error={action.error} />
        <button className="login-submit" type="submit" disabled={action.busy}>Ingresar</button>
      </form>
    </main>
  );
}
