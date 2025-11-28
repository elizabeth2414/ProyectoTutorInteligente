// src/context/AuthContext.js
import { createContext, useContext, useState } from "react";
import toast from "react-hot-toast";

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);

  // ✅ URL base correcta según tu backend
  const API_URL = "http://localhost:8000/api/v1";


  const register = async (formData) => {
    try {
      const res = await fetch(`${API_URL}/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(formData),
      });

      if (!res.ok) {
        const error = await res.json();
        throw new Error(error.detail || "Error desconocido");
      }

      const data = await res.json();

      setUser({
        id: data.id,
        email: data.email,
        nombre: data.nombre,
        apellido: data.apellido,
        activo: data.activo,
      });
      setToken(data.access_token);

      toast.success("Registro exitoso");
      return data;
    } catch (err) {
      console.error("Error en registro:", err);
      toast.error("Error al registrar: " + err.message);
      throw err;
    }
  };

  const login = async (formData) => {
    try {
      const res = await fetch(`${API_URL}/login`, {
        method: "POST",
        body: new URLSearchParams(formData),
      });

      if (!res.ok) {
        const error = await res.json();
        throw new Error(error.detail || "Error desconocido");
      }

      const data = await res.json();
      setToken(data.access_token);
      toast.success("Inicio de sesión exitoso");
      return data;
    } catch (err) {
      console.error("Error en login:", err);
      toast.error("Error al iniciar sesión: " + err.message);
      throw err;
    }
  };

  return (
    <AuthContext.Provider value={{ user, token, setUser, setToken, register, login }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
