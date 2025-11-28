import { motion } from 'framer-motion';
import { Loader2 } from 'lucide-react';

const Loading = ({ 
  size = 'md', 
  message = 'Cargando...', 
  fullScreen = false 
}) => {
  const sizes = {
    sm: 24,
    md: 40,
    lg: 56,
    xl: 72,
  };

  const containerClasses = fullScreen
    ? 'fixed inset-0 flex flex-col items-center justify-center bg-white bg-opacity-90 z-50'
    : 'flex flex-col items-center justify-center p-8';

  return (
    <div className={containerClasses}>
      <motion.div
        animate={{ rotate: 360 }}
        transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
        className="text-primary-500"
      >
        <Loader2 size={sizes[size]} />
      </motion.div>
      {message && (
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="mt-4 text-gray-600 font-medium"
        >
          {message}
        </motion.p>
      )}
    </div>
  );
};

export default Loading;