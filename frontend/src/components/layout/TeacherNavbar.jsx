import React, { useState } from 'react';
import { BookOpen, Menu, X, Home, Users, BarChart3, BookMarked, Settings, LogOut, Bell } from 'lucide-react';

const TeacherNavbar = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [showProfileMenu, setShowProfileMenu] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);

  return (
    <nav className="bg-white shadow-lg sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-20">
          {/* Logo */}
          <div className="flex items-center space-x-3">
            <div className="bg-gradient-to-br from-blue-500 to-indigo-600 p-2 rounded-xl shadow-lg transform hover:scale-110 transition-transform cursor-pointer">
              <BookOpen className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-xl sm:text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                ReadSmart AI
              </h1>
              <p className="text-xs text-gray-600 hidden sm:block">Panel Docente</p>
            </div>
          </div>

          {/* Desktop Menu */}
          <div className="hidden lg:flex items-center space-x-2">
            <a href="/teacher/dashboard" className="flex items-center space-x-2 px-4 py-2 rounded-lg text-gray-700 hover:bg-blue-100 hover:text-blue-600 transition-colors font-medium">
              <Home className="w-4 h-4" />
              <span>Dashboard</span>
            </a>
            <a href="/teacher/students" className="flex items-center space-x-2 px-4 py-2 rounded-lg text-gray-700 hover:bg-purple-100 hover:text-purple-600 transition-colors font-medium">
              <Users className="w-4 h-4" />
              <span>Estudiantes</span>
            </a>
            <a href="/teacher/reports" className="flex items-center space-x-2 px-4 py-2 rounded-lg text-gray-700 hover:bg-green-100 hover:text-green-600 transition-colors font-medium">
              <BarChart3 className="w-4 h-4" />
              <span>Reportes</span>
            </a>
            <a href="/teacher/library" className="flex items-center space-x-2 px-4 py-2 rounded-lg text-gray-700 hover:bg-yellow-100 hover:text-yellow-600 transition-colors font-medium">
              <BookMarked className="w-4 h-4" />
              <span>Biblioteca</span>
            </a>
            
            {/* Notificaciones */}
            <div className="relative ml-4">
              <button 
                onClick={() => setShowNotifications(!showNotifications)}
                className="p-2 rounded-lg hover:bg-gray-100 relative"
              >
                <Bell className="w-5 h-5 text-gray-600" />
                <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
              </button>

              {/* Dropdown Notificaciones */}
              {showNotifications && (
                <div className="absolute right-0 mt-2 w-80 bg-white rounded-xl shadow-xl border border-gray-100 py-2 max-h-96 overflow-y-auto">
                  <div className="px-4 py-2 border-b">
                    <h3 className="font-bold text-gray-800">Notificaciones</h3>
                  </div>
                  <div className="divide-y">
                    <div className="px-4 py-3 hover:bg-gray-50 cursor-pointer">
                      <p className="text-sm font-medium text-gray-800">Ana completó "El Principito"</p>
                      <p className="text-xs text-gray-500">Hace 5 minutos</p>
                    </div>
                    <div className="px-4 py-3 hover:bg-gray-50 cursor-pointer">
                      <p className="text-sm font-medium text-gray-800">3 estudiantes necesitan ayuda</p>
                      <p className="text-xs text-gray-500">Hace 1 hora</p>
                    </div>
                    <div className="px-4 py-3 hover:bg-gray-50 cursor-pointer">
                      <p className="text-sm font-medium text-gray-800">Reporte semanal disponible</p>
                      <p className="text-xs text-gray-500">Hace 2 horas</p>
                    </div>
                  </div>
                  <div className="px-4 py-2 border-t">
                    <a href="/teacher/notifications" className="text-sm text-blue-600 hover:underline">Ver todas</a>
                  </div>
                </div>
              )}
            </div>

            {/* Perfil de usuario Desktop */}
            <div className="relative ml-2">
              <button 
                onClick={() => setShowProfileMenu(!showProfileMenu)}
                className="flex items-center space-x-3 bg-gradient-to-r from-blue-100 to-indigo-100 px-4 py-2 rounded-full hover:shadow-md transition-shadow"
              >
                <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center text-white font-bold text-sm">
                  P
                </div>
                <span className="font-medium text-gray-700">Prof. García</span>
              </button>

              {/* Dropdown Menu */}
              {showProfileMenu && (
                <div className="absolute right-0 mt-2 w-48 bg-white rounded-xl shadow-xl border border-gray-100 py-2">
                  <a href="/teacher/profile" className="flex items-center space-x-2 px-4 py-2 hover:bg-gray-50 text-gray-700">
                    <Settings className="w-4 h-4" />
                    <span>Mi Perfil</span>
                  </a>
                  <a href="/teacher/settings" className="flex items-center space-x-2 px-4 py-2 hover:bg-gray-50 text-gray-700">
                    <Settings className="w-4 h-4" />
                    <span>Configuración</span>
                  </a>
                  <hr className="my-2" />
                  <button className="w-full flex items-center space-x-2 px-4 py-2 hover:bg-red-50 text-red-600">
                    <LogOut className="w-4 h-4" />
                    <span>Cerrar Sesión</span>
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Mobile: Notificaciones y Avatar */}
          <div className="flex items-center space-x-3 lg:hidden">
            {/* Notificaciones Mobile */}
            <button className="p-2 rounded-lg hover:bg-gray-100 relative">
              <Bell className="w-5 h-5 text-gray-600" />
              <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
            </button>
            {/* Avatar */}
            <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center text-white font-bold text-sm">
              P
            </div>
            {/* Hamburger button */}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2 rounded-lg hover:bg-gray-100"
            >
              {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu */}
      {mobileMenuOpen && (
        <div className="lg:hidden bg-white border-t">
          <div className="px-4 py-2 space-y-1">
            <a href="/teacher/dashboard" className="flex items-center space-x-2 px-4 py-3 rounded-lg text-gray-700 hover:bg-blue-100 font-medium">
              <Home className="w-5 h-5" />
              <span>Dashboard</span>
            </a>
            <a href="/teacher/students" className="flex items-center space-x-2 px-4 py-3 rounded-lg text-gray-700 hover:bg-purple-100 font-medium">
              <Users className="w-5 h-5" />
              <span>Estudiantes</span>
            </a>
            <a href="/teacher/reports" className="flex items-center space-x-2 px-4 py-3 rounded-lg text-gray-700 hover:bg-green-100 font-medium">
              <BarChart3 className="w-5 h-5" />
              <span>Reportes</span>
            </a>
            <a href="/teacher/library" className="flex items-center space-x-2 px-4 py-3 rounded-lg text-gray-700 hover:bg-yellow-100 font-medium">
              <BookMarked className="w-5 h-5" />
              <span>Biblioteca</span>
            </a>
            <div className="border-t pt-2 space-y-1">
              <a href="/teacher/profile" className="flex items-center space-x-2 px-4 py-3 rounded-lg text-gray-700 hover:bg-gray-100 font-medium">
                <Settings className="w-5 h-5" />
                <span>Mi Perfil</span>
              </a>
              <button className="w-full flex items-center space-x-2 px-4 py-3 rounded-lg text-red-600 hover:bg-red-50 font-medium">
                <LogOut className="w-5 h-5" />
                <span>Cerrar Sesión</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </nav>
  );
};

export default TeacherNavbar;