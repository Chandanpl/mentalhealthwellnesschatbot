import { motion } from 'framer-motion';
import { ReactNode } from 'react';

interface DashboardCardProps {
  title: string;
  children: ReactNode;
  className?: string;
}

export const DashboardCard = ({ title, children, className = '' }: DashboardCardProps) => {
  return (
    <motion.div
      className={`bg-white/70 backdrop-blur-md rounded-2xl p-6 border border-gray-200/50 shadow-sm hover:shadow-md transition-shadow ${className}`}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
    >
      <h2 className="text-lg font-semibold text-gray-800 mb-4">{title}</h2>
      {children}
    </motion.div>
  );
};
