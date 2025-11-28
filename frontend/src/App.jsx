import { useState, useEffect } from "react";
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "react-hot-toast";
import { AuthProvider } from "@/context/AuthContext";
import ProtectedRoute from "./components/common/ProtectedRoute";
import { ROUTES, ROLES } from "./utils/constants";
import "./utils/lameGlobal";

// Pages - Auth
import Login from "./pages/auth/Login";
import Register from "./pages/auth/Register";
import ForgotPassword from "./pages/auth/ForgotPassword";
import Landing from "./pages/auth/Landing";

// Pages - Student
import StudentDashboard from "./pages/student/Dashboard";
import ReadingSession from "./pages/student/ReadingSession";
import PracticeMode from "./pages/student/PracticeMode";
import StudentActivities from "./pages/student/Activities";
import StudentRewards from "./pages/student/Rewards";
import StudentProfile from "./pages/student/Profile";

// Pages - Parent
import ParentDashboard from "./pages/parent/Dashboard";

// Pages - Otros
import Unauthorized from "./pages/Unauthorized";
import NotFound from "./pages/NotFound";

// Componentes
import AudioRecorder from "./components/student/AudioRecorder";

// Crear cliente de React Query
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 5 * 60 * 1000,
    },
  },
});

// Componente de carga inicial
function LoadingScreen() {
  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-100">
      <h1 className="text-2xl font-bold text-gray-700">Cargando aplicación...</h1>
    </div>
  );
}

function App() {
  const [loadingApp, setLoadingApp] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => setLoadingApp(false), 2000);
    return () => clearTimeout(timer);
  }, []);

  if (loadingApp) return <LoadingScreen />;

  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <AuthProvider>
          <div className="App min-h-screen bg-gray-50">
            <Routes>
              {/* ✅ Landing como pantalla inicial */}
              <Route path="/" element={<Landing />} />

              {/* Rutas públicas */}
              <Route path={ROUTES.LOGIN} element={<Login />} />
              <Route path={ROUTES.REGISTER} element={<Register />} />
              <Route path={ROUTES.FORGOT_PASSWORD} element={<ForgotPassword />} />

              {/* Rutas protegidas - Estudiante */}
              <Route
                path={ROUTES.STUDENT_DASHBOARD}
                element={
                  <ProtectedRoute allowedRoles={[ROLES.STUDENT]}>
                    <StudentDashboard />
                  </ProtectedRoute>
                }
              />
              <Route
                path={ROUTES.STUDENT_READING}
                element={
                  <ProtectedRoute allowedRoles={[ROLES.STUDENT]}>
                    <ReadingSession />
                  </ProtectedRoute>
                }
              />
              <Route
                path={ROUTES.STUDENT_PRACTICE}
                element={
                  <ProtectedRoute allowedRoles={[ROLES.STUDENT]}>
                    <PracticeMode />
                  </ProtectedRoute>
                }
              />
              <Route
                path={ROUTES.STUDENT_ACTIVITIES}
                element={
                  <ProtectedRoute allowedRoles={[ROLES.STUDENT]}>
                    <StudentActivities />
                  </ProtectedRoute>
                }
              />
              <Route
                path={ROUTES.STUDENT_REWARDS}
                element={
                  <ProtectedRoute allowedRoles={[ROLES.STUDENT]}>
                    <StudentRewards />
                  </ProtectedRoute>
                }
              />
              <Route
                path={ROUTES.STUDENT_PROFILE}
                element={
                  <ProtectedRoute allowedRoles={[ROLES.STUDENT]}>
                    <StudentProfile />
                  </ProtectedRoute>
                }
              />

              {/* Rutas protegidas - Padre */}
              <Route
                path={ROUTES.PARENT_DASHBOARD}
                element={
                  <ProtectedRoute allowedRoles={[ROLES.PARENT]}>
                    <ParentDashboard />
                  </ProtectedRoute>
                }
              />

              {/* Rutas de error */}
              <Route path={ROUTES.UNAUTHORIZED} element={<Unauthorized />} />
              <Route path={ROUTES.NOT_FOUND} element={<NotFound />} />
              <Route path="*" element={<Navigate to={ROUTES.NOT_FOUND} replace />} />
            </Routes>
          </div>

          {/* Componente fuera de rutas */}
          <div className="p-4">
            <h1 className="text-lg font-semibold">Grabador de audio</h1>
            <AudioRecorder />
          </div>

          {/* Toaster para notificaciones */}
          <Toaster
            position="top-right"
            toastOptions={{
              duration: 4000,
              style: {
                background: "#363636",
                color: "#fff",
              },
              success: {
                duration: 3000,
                iconTheme: {
                  primary: "#10b981",
                  secondary: "#fff",
                },
              },
              error: {
                duration: 5000,
                iconTheme: {
                  primary: "#ef4444",
                  secondary: "#fff",
                },
              },
            }}
          />
        </AuthProvider>
      </Router>
    </QueryClientProvider>
  );
}

export default App;
