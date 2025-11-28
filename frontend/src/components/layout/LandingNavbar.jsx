import React, { useState } from 'react';
import { BookOpen, Menu, X, LogIn, UserPlus } from 'lucide-react';

const LandingNavbar = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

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
              <p className="text-xs text-gray-600 hidden sm:block">Tutor de Lectura Inteligente</p>
            </div>
          </div>

          {/* Desktop Menu */}
          <div className="hidden lg:flex items-center space-x-2">
            <a href="#inicio" className="px-4 py-2 rounded-lg text-gray-700 hover:bg-purple-100 hover:text-purple-600 transition-colors font-medium">
              Inicio
            </a>
            <a href="#caracteristicas" className="px-4 py-2 rounded-lg text-gray-700 hover:bg-blue-100 hover:text-blue-600 transition-colors font-medium">
              Características
            </a>
            <a href="#planes" className="px-4 py-2 rounded-lg text-gray-700 hover:bg-green-100 hover:text-green-600 transition-colors font-medium">
              Planes
            </a>
            <a href="#sobre-nosotros" className="px-4 py-2 rounded-lg text-gray-700 hover:bg-yellow-100 hover:text-yellow-600 transition-colors font-medium">
              Sobre Nosotros
            </a>
            
            {/* Botones de acción */}
            <div className="flex items-center space-x-3 ml-4">
              <button className="flex items-center space-x-2 px-4 py-2 rounded-lg text-purple-600 hover:bg-purple-50 transition-colors font-medium border border-purple-200">
                <LogIn className="w-4 h-4" />
                <span>Iniciar Sesión</span>
              </button>
              <button className="flex items-center space-x-2 px-4 py-2 rounded-lg bg-gradient-to-r from-purple-500 to-pink-500 text-white hover:shadow-lg transition-shadow font-medium">
                <UserPlus className="w-4 h-4" />
                <span>Registrarse</span>
              </button>
            </div>
          </div>

          {/* Mobile menu button */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="lg:hidden p-2 rounded-lg hover:bg-gray-100"
          >
            {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {/* Mobile Menu */}
      {mobileMenuOpen && (
        <div className="lg:hidden bg-white border-t">
          <div className="px-4 py-2 space-y-1">
            <a href="#inicio" className="block px-4 py-3 rounded-lg text-gray-700 hover:bg-purple-100 font-medium">
              🏠 Inicio
            </a>
            <a href="#caracteristicas" className="block px-4 py-3 rounded-lg text-gray-700 hover:bg-blue-100 font-medium">
              ✨ Características
            </a>
            <a href="#planes" className="block px-4 py-3 rounded-lg text-gray-700 hover:bg-green-100 font-medium">
              💎 Planes
            </a>
            <a href="#sobre-nosotros" className="block px-4 py-3 rounded-lg text-gray-700 hover:bg-yellow-100 font-medium">
              📖 Sobre Nosotros
            </a>
            <div className="border-t pt-2 space-y-2">
              <button className="w-full flex items-center justify-center space-x-2 px-4 py-3 rounded-lg text-purple-600 hover:bg-purple-50 font-medium border border-purple-200">
                <LogIn className="w-4 h-4" />
                <span>Iniciar Sesión</span>
              </button>
              <button className="w-full flex items-center justify-center space-x-2 px-4 py-3 rounded-lg bg-gradient-to-r from-purple-500 to-pink-500 text-white font-medium">
                <UserPlus className="w-4 h-4" />
                <span>Registrarse</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </nav>
  );
};

export default LandingNavbar;