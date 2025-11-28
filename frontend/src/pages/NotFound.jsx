import { motion } from 'framer-motion';
import { FileQuestion, Home } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import Button from '../components/common/Button';
import { ROUTES } from '../utils/constants';

const NotFound = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50 flex items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-center max-w-md"
      >
        <div className="text-9xl font-bold text-primary-500 mb-4">
          404
        </div>
        <div className="w-24 h-24 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-6">
          <FileQuestion className="text-primary-600" size={48} />
        </div>
        <h1 className="text-3xl font-bold text-gray-800 mb-4">
          Página No Encontrada
        </h1>
        <p className="text-gray-600 mb-8">
          Lo sentimos, la página que buscas no existe.
        </p>
        <Button
          onClick={() => navigate(ROUTES.HOME)}
          icon={<Home size={20} />}
        >
          Ir al inicio
        </Button>
      </motion.div>
    </div>
  );
};

export default NotFound;