import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { useMood } from '../context/MoodContext';

export const MoodOrb = () => {
  const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });
  const { theme } = useMood();

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      setMousePosition({ x: e.clientX, y: e.clientY });
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, []);

  const calculateRotation = () => {
    const orbX = window.innerWidth - 120;
    const orbY = window.innerHeight - 120;
    const deltaX = mousePosition.x - orbX;
    const deltaY = mousePosition.y - orbY;
    const angle = Math.atan2(deltaY, deltaX) * (180 / Math.PI);
    return angle;
  };

  return (
    <motion.div
      className="fixed bottom-8 right-8 z-50 pointer-events-none"
      initial={{ scale: 0, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      transition={{ duration: 0.5, delay: 0.2 }}
    >
      <motion.div
        className="relative w-24 h-24"
        animate={{ rotate: calculateRotation() / 4 }}
        transition={{ type: 'spring', stiffness: 50, damping: 15 }}
      >
        <motion.div
          className="absolute inset-0 rounded-full blur-xl opacity-40"
          style={{ backgroundColor: theme.accent }}
          animate={{
            scale: [1, 1.2, 1],
          }}
          transition={{
            duration: 3,
            repeat: Infinity,
            ease: 'easeInOut',
          }}
        />
        <motion.div
          className="absolute inset-2 rounded-full backdrop-blur-sm flex items-center justify-center"
          style={{
            background: `radial-gradient(circle at 30% 30%, ${theme.accent}dd, ${theme.accent}88)`,
            boxShadow: `0 0 40px ${theme.accent}66`,
          }}
          animate={{
            y: [0, -5, 0],
          }}
          transition={{
            duration: 2,
            repeat: Infinity,
            ease: 'easeInOut',
          }}
        >
          <motion.div
            className="w-3 h-3 rounded-full bg-white"
            style={{ marginLeft: '-10px', marginTop: '-10px' }}
            animate={{
              scale: [1, 1.3, 1],
              opacity: [0.8, 1, 0.8],
            }}
            transition={{
              duration: 2,
              repeat: Infinity,
            }}
          />
        </motion.div>
      </motion.div>
    </motion.div>
  );
};
