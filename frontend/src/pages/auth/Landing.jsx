import React from 'react';
import LandingNavbar from "../../components/layout/LandingNavbar";
import Footer from "../../components/layout/Footer";
import { Sparkles, BookMarked, Trophy, Users, Star } from 'lucide-react';

const Landing = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-blue-50 to-pink-50">
      {/* Navbar */}
      <LandingNavbar />

      {/* Hero Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12">
        <div className="text-center mb-8 sm:mb-12">
          <div className="inline-flex items-center justify-center p-3 bg-yellow-100 rounded-full mb-4">
            <Sparkles className="w-6 h-6 sm:w-8 sm:h-8 text-yellow-600" />
          </div>
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-gray-900 mb-4 px-4">
            ¡Bienvenido a tu aventura de lectura! 📚
          </h2>
          <p className="text-lg sm:text-xl text-gray-600 max-w-2xl mx-auto px-4">
            Descubre historias mágicas, mejora tu lectura y diviértete aprendiendo con tu asistente inteligente
          </p>
        </div>

        {/* Feature Cards */}
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6 mb-8 sm:mb-12">
          {/* Card 1 */}
          <div className="bg-white rounded-2xl shadow-xl p-6 transform hover:scale-105 transition-transform cursor-pointer border-2 border-transparent hover:border-purple-300">
            <div className="bg-gradient-to-br from-purple-400 to-purple-600 w-14 h-14 sm:w-16 sm:h-16 rounded-2xl flex items-center justify-center mb-4 shadow-lg">
              <BookMarked className="w-7 h-7 sm:w-8 sm:h-8 text-white" />
            </div>
            <h3 className="text-lg sm:text-xl font-bold text-gray-900 mb-2">Lecturas Personalizadas</h3>
            <p className="text-sm sm:text-base text-gray-600 mb-4">
              Historias adaptadas a tu nivel y gustos. ¡Cada día una nueva aventura!
            </p>
            <button className="w-full bg-gradient-to-r from-purple-500 to-purple-600 text-white py-2.5 sm:py-3 rounded-xl font-semibold hover:shadow-lg transition-shadow text-sm sm:text-base">
              Comenzar a Leer
            </button>
          </div>

          {/* Card 2 */}
          <div className="bg-white rounded-2xl shadow-xl p-6 transform hover:scale-105 transition-transform cursor-pointer border-2 border-transparent hover:border-blue-300">
            <div className="bg-gradient-to-br from-blue-400 to-blue-600 w-14 h-14 sm:w-16 sm:h-16 rounded-2xl flex items-center justify-center mb-4 shadow-lg">
              <Trophy className="w-7 h-7 sm:w-8 sm:h-8 text-white" />
            </div>
            <h3 className="text-lg sm:text-xl font-bold text-gray-900 mb-2">Gana Recompensas</h3>
            <p className="text-sm sm:text-base text-gray-600 mb-4">
              Completa retos, gana medallas y desbloquea avatares especiales
            </p>
            <button className="w-full bg-gradient-to-r from-blue-500 to-blue-600 text-white py-2.5 sm:py-3 rounded-xl font-semibold hover:shadow-lg transition-shadow text-sm sm:text-base">
              Ver Recompensas
            </button>
          </div>

          {/* Card 3 */}
          <div className="bg-white rounded-2xl shadow-xl p-6 transform hover:scale-105 transition-transform cursor-pointer border-2 border-transparent hover:border-green-300 sm:col-span-2 lg:col-span-1">
            <div className="bg-gradient-to-br from-green-400 to-green-600 w-14 h-14 sm:w-16 sm:h-16 rounded-2xl flex items-center justify-center mb-4 shadow-lg">
              <Users className="w-7 h-7 sm:w-8 sm:h-8 text-white" />
            </div>
            <h3 className="text-lg sm:text-xl font-bold text-gray-900 mb-2">Aprende en Comunidad</h3>
            <p className="text-sm sm:text-base text-gray-600 mb-4">
              Comparte con amigos, participa en clubes de lectura y aprende juntos
            </p>
            <button className="w-full bg-gradient-to-r from-green-500 to-green-600 text-white py-2.5 sm:py-3 rounded-xl font-semibold hover:shadow-lg transition-shadow text-sm sm:text-base">
              Unirse a Comunidad
            </button>
          </div>
        </div>

        {/* Stats Section */}
        <div className="bg-white rounded-2xl shadow-xl p-6 sm:p-8 mb-8 sm:mb-12">
          <h3 className="text-xl sm:text-2xl font-bold text-center text-gray-900 mb-6 sm:mb-8">
            La Comunidad ReadSmart AI ⭐
          </h3>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6">
            <div className="text-center">
              <div className="text-3xl sm:text-4xl font-bold text-purple-600 mb-2">10,000+</div>
              <div className="text-sm sm:text-base text-gray-600">Estudiantes Activos</div>
            </div>
            <div className="text-center">
              <div className="text-3xl sm:text-4xl font-bold text-blue-600 mb-2">500+</div>
              <div className="text-sm sm:text-base text-gray-600">Historias Disponibles</div>
            </div>
            <div className="text-center">
              <div className="text-3xl sm:text-4xl font-bold text-green-600 mb-2">95%</div>
              <div className="text-sm sm:text-base text-gray-600">Satisfacción</div>
            </div>
            <div className="text-center">
              <div className="text-3xl sm:text-4xl font-bold text-yellow-600 mb-2">1M+</div>
              <div className="text-sm sm:text-base text-gray-600">Lecturas Completadas</div>
            </div>
          </div>
        </div>

        {/* About Section */}
        <div className="bg-gradient-to-r from-purple-500 to-pink-500 rounded-2xl shadow-2xl p-6 sm:p-8 text-white">
          <div className="max-w-3xl mx-auto text-center">
            <Sparkles className="w-10 h-10 sm:w-12 sm:h-12 mx-auto mb-4" />
            <h3 className="text-2xl sm:text-3xl font-bold mb-4">Sobre ReadSmart AI</h3>
            <p className="text-base sm:text-lg mb-6 opacity-90">
              Somos tu compañero inteligente de lectura que usa tecnología avanzada para hacer que aprender a leer sea divertido, personalizado y efectivo. Nuestro asistente AI te acompaña en cada paso, adapta las historias a tu nivel y celebra cada uno de tus logros.
            </p>
            <div className="flex flex-wrap justify-center gap-3 sm:gap-4">
              <div className="bg-white/20 backdrop-blur-sm rounded-xl px-4 sm:px-6 py-3">
                <Star className="w-6 h-6 mx-auto mb-2 fill-white" />
                <div className="font-bold text-xl sm:text-2xl">AI Personalizado</div>
                <div className="text-xs sm:text-sm">Adapta a tu nivel</div>
              </div>
              <div className="bg-white/20 backdrop-blur-sm rounded-xl px-4 sm:px-6 py-3">
                <Trophy className="w-6 h-6 mx-auto mb-2" />
                <div className="font-bold text-xl sm:text-2xl">Gamificación</div>
                <div className="text-xs sm:text-sm">Aprende jugando</div>
              </div>
              <div className="bg-white/20 backdrop-blur-sm rounded-xl px-4 sm:px-6 py-3">
                <Users className="w-6 h-6 mx-auto mb-2" />
                <div className="font-bold text-xl sm:text-2xl">Comunidad</div>
                <div className="text-xs sm:text-sm">Aprende en grupo</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <Footer />
    </div>
  );
};

export default Landing;