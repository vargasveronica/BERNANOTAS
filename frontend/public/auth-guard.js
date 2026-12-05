(function () {
  "use strict";

  document.documentElement.style.visibility = "hidden";

  const API = "http://localhost:8000/api";

  async function comprobarSesion() {
    try {
      const respuesta = await fetch(`${API}/auth/me/`, {
        method: "GET",
        credentials: "include",
        cache: "no-store",
        headers: {
          "Accept": "application/json"
        }
      });

      if (!respuesta.ok) {
        window.location.replace("/login");
        return;
      }

      const datos = await respuesta.json();

      if (datos.autenticado !== true) {
        window.location.replace("/login");
        return;
      }

      document.documentElement.style.visibility = "visible";

    } catch (error) {
      console.error("No se pudo comprobar la sesión:", error);
      window.location.replace("/login?error=conexion");
    }
  }

  comprobarSesion();
})();