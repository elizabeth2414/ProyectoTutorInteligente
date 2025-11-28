import React from 'react';
import { BookOpen, Facebook, Twitter, Instagram, Youtube, Mail } from 'lucide-react';

const Footer = () => {
  return (
    <footer className="bg-gray-900 text-white mt-12 sm:mt-20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 sm:gap-8">
          {/* Column 1 - Logo y descripción */}
          <div>
            <div className="flex items-center space-x-2 mb-4">
              <div className="bg-gradient-to-br from-purple-500 to-pink-500 p-2 rounded-lg">
                <BookOpen className="w-5 h-5 sm:w-6 sm:h-6 text-white" />
              </div>
              <div className="font-bold text-base sm:text-lg">ReadSmart AI</div>
            </div>
            <p className="text-gray-400 text-xs sm:text-sm mb-4">
              Transformando la lectura en una aventura mágica para cada niño
            </p>
            {/* Redes sociales */}
            <div className="flex space-x-3">
              <a href="#" className="p-2 bg-gray-800 rounded-lg hover:bg-purple-600 transition-colors">
                <Facebook className="w-4 h-4" />
              </a>
              <a href="#" className="p-2 bg-gray-800 rounded-lg hover:bg-blue-500 transition-colors">
                <Twitter className="w-4 h-4" />
              </a>
              <a href="#" className="p-2 bg-gray-800 rounded-lg hover:bg-pink-600 transition-colors">
                <Instagram className="w-4 h-4" />
              </a>
              <a href="#" className="p-2 bg-gray-800 rounded-lg hover:bg-red-600 transition-colors">
                <Youtube className="w-4 h-4" />
              </a>
            </div>
          </div>

          {/* Column 2 - Para Estudiantes */}
          <div>
            <h4 className="font-bold mb-4 text-sm sm:text-base">Para Estudiantes</h4>
            <ul className="space-y-2 text-gray-400 text-xs sm:text-sm">
              <li>
                <a href="/student/readings" className="hover:text-white transition-colors">
                  📚 Mis Lecturas
                </a>
              </li>
              <li>
                <a href="/student/achievements" className="hover:text-white transition-colors">
                  🏆 Mis Logros
                </a>
              </li>
              <li>
                <a href="/student/community" className="hover:text-white transition-colors">
                  👥 Comunidad
                </a>
              </li>
              <li>
                <a href="/help" className="hover:text-white transition-colors">
                  ❓ Ayuda
                </a>
              </li>
            </ul>
          </div>

          {/* Column 3 - Para Docentes */}
          <div>
            <h4 className="font-bold mb-4 text-sm sm:text-base">Para Docentes</h4>
            <ul className="space-y-2 text-gray-400 text-xs sm:text-sm">
              <li>
                <a href="/teacher/dashboard" className="hover:text-white transition-colors">
                  📊 Dashboard
                </a>
              </li>
              <li>
                <a href="/teacher/students" className="hover:text-white transition-colors">
                  👨‍🎓 Gestionar Estudiantes
                </a>
              </li>
              <li>
                <a href="/teacher/reports" className="hover:text-white transition-colors">
                  📈 Reportes
                </a>
              </li>
              <li>
                <a href="/teacher/resources" className="hover:text-white transition-colors">
                  📖 Recursos
                </a>
              </li>
            </ul>
          </div>

          {/* Column 4 - Contacto y Legal */}
          <div>
            <h4 className="font-bold mb-4 text-sm sm:text-base">Contacto</h4>
            <ul className="space-y-2 text-gray-400 text-xs sm:text-sm mb-4">
              <li>
                <a href="/support" className="hover:text-white transition-colors">
                  💬 Soporte
                </a>
              </li>
              <li>
                <a href="/privacy" className="hover:text-white transition-colors">
                  🔒 Privacidad
                </a>
              </li>
              <li>
                <a href="/terms" className="hover:text-white transition-colors">
                  📄 Términos
                </a>
              </li>
              <li>
                <a href="/about" className="hover:text-white transition-colors">
                  ℹ️ Acerca de
                </a>
              </li>
            </ul>
            {/* Newsletter */}
            <div className="flex items-center space-x-2 bg-gray-800 rounded-lg px-3 py-2">
              <Mail className="w-4 h-4 text-gray-400" />
              <input 
                type="email" 
                placeholder="Tu email" 
                className="bg-transparent text-xs text-white placeholder-gray-500 outline-none flex-1"
              />
            </div>
          </div>
        </div>

        {/* Copyright y créditos */}
        <div className="border-t border-gray-800 mt-6 sm:mt-8 pt-6 sm:pt-8 text-center text-gray-400 text-xs sm:text-sm">
          <p>© 2024 ReadSmart AI - Tutor de Lectura Inteligente. Todos los derechos reservados.</p>
          <p className="mt-2">Hecho con ❤️ para hacer que la lectura sea divertida</p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;