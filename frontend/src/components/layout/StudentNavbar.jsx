import React, { useState } from 'react';
import { BookOpen, Menu, X, Home, BookMarked, Trophy, Users, Star, Settings, LogOut } from 'lucide-react';

const StudentNavbar = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [showProfileMenu, setShowProfileMenu] = useState(false);

  return (
    <nav className="bg-white shadow-lg sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-20">
          {/* Logo */}
          <div className="flex items-center space-x-3">
            <div className="bg-gradient-to-br from-purple-500 to-pink-500 p-2 rounded-xl shadow-lg transform hover:scale-110 transition-transform cursor-pointer">
              <BookOpen className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-xl sm:text-2xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                ReadSmart AI
              </h1>
              <p className="text-xs text-gray-600 hidden sm:block">¡Hola, Ana! 👋</p>
            </div>
          </div>

          {/* Desktop Menu */}
          <div className="hidden lg:flex items-center space-x-2">
            <a href="/student/dashboard" className="flex items-center space-x-2 px-4 py-2 rounded-lg text-gray-700 hover:bg-purple-100 hover:text-purple-600 transition-colors font-medium">
              <Home className="w-4 h-4" />
              <span>Inicio</span>
            </a>
            <a href="/student/readings" className="flex items-center space-x-2 px-4 py-2 rounded-lg text-gray-700 hover:bg-blue-100 hover:text-blue-600 transition-colors font-medium">
              <BookMarked className="w-4 h-4" />
              <span>Mis Lecturas</span>
            </a>
            <a href="/student/achievements" className="flex items-center space-x-2 px-4 py-2 rounded-lg text-gray-700 hover:bg-yellow-100 hover:text-yellow-600 transition-colors font-medium">
              <Trophy className="w-4 h-4" />
              <span>Logros</span>
            </a>
            <a href="/student/community" className="flex items-center space-x-2 px-4 py-2 rounded-lg text-gray-700 hover:bg-green-100 hover:text-green-600 transition-colors font-medium">
              <Users className="w-4 h-4" />
              <span>Comunidad</span>
            </a>
            
            {/* Puntos del estudiante */}
            <div className="flex items-center space-x-2 bg-gradient-to-r from-yellow-100 to-orange-100 px-4 py-2 rounded-full ml-4">
              <Star className="w-5 h-5 text-yellow-600 fill-yellow-600" />
              <span className="font-bold text-gray-800">350 pts</span>
            </div>

            {/* Perfil de usuario Desktop */}
            <div className="relative ml-4">
              <button 
                onClick={() => setShowProfileMenu(!showProfileMenu)}
                className="flex items-center space-x-3 bg-gradient-to-r from-purple-100 to-pink-100 px-4 py-2 rounded-full hover:shadow-md transition-shadow"
              >
                <div className="w-8 h-8 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center text-white font-bold text-sm">
                  A
                </div>
                <span className="font-medium text-gray-700">Ana</span>
              </button>

              {/* Dropdown Menu */}
              {showProfileMenu && (
                <div className="absolute right-0 mt-2 w-48 bg-white rounded-xl shadow-xl border border-gray-100 py-2">
                  <a href="/student/profile" className="flex items-center space-x-2 px-4 py-2 hover:bg-gray-50 text-gray-700">
                    <Settings className="w-4 h-4" />
                    <span>Mi Perfil</span>
                  </a>
                  <a href="/student/settings" className="flex items-center space-x-2 px-4 py-2 hover:bg-gray-50 text-gray-700">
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

          {/* Mobile: Puntos y Avatar */}
          <div className="flex items-center space-x-3 lg:hidden">
            {/* Puntos */}
            <div className="flex items-center space-x-1 bg-gradient-to-r from-yellow-100 to-orange-100 px-3 py-1 rounded-full">
              <Star className="w-4 h-4 text-yellow-600 fill-yellow-600" />
              <span className="font-bold text-sm text-gray-800">350</span>
            </div>
            {/* Avatar */}
            <div className="w-8 h-8 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center text-white font-bold text-sm">
              A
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
            <a href="/student/dashboard" className="flex items-center space-x-2 px-4 py-3 rounded-lg text-gray-700 hover:bg-purple-100 font-medium">
              <Home className="w-5 h-5" />
              <span>Inicio</span>
            </a>
            <a href="/student/readings" className="flex items-center space-x-2 px-4 py-3 rounded-lg text-gray-700 hover:bg-blue-100 font-medium">
              <BookMarked className="w-5 h-5" />
              <span>Mis Lecturas</span>
            </a>
            <a href="/student/achievements" className="flex items-center space-x-2 px-4 py-3 rounded-lg text-gray-700 hover:bg-yellow-100 font-medium">
              <Trophy className="w-5 h-5" />
              <span>Mis Logros</span>
            </a>
            <a href="/student/community" className="flex items-center space-x-2 px-4 py-3 rounded-lg text-gray-700 hover:bg-green-100 font-medium">
              <Users className="w-5 h-5" />
              <span>Comunidad</span>
            </a>
            <div className="border-t pt-2 space-y-1">
              <a href="/student/profile" className="flex items-center space-x-2 px-4 py-3 rounded-lg text-gray-700 hover:bg-gray-100 font-medium">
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

export default StudentNavbar;