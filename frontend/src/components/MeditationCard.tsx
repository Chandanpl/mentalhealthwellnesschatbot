import { motion } from 'framer-motion';
import { Play } from 'lucide-react';

interface MeditationCardProps {
  title: string;
  description: string;
  duration: string;
  color: string;
  icon: React.ReactNode;
}

export const MeditationCard = ({ title, description, duration, color, icon }: MeditationCardProps) => {
  return (
    <motion.div
      className={`relative overflow-hidden rounded-2xl p-6 ${color} bg-gradient-to-br backdrop-blur-sm border border-white/20 shadow-lg group cursor-pointer`}
      whileHover={{ scale: 1.03, y: -5 }}
      whileTap={{ scale: 0.98 }}
    >
      <div className="relative z-10">
        <div className="flex justify-between items-start mb-4">
          <div className="w-12 h-12 bg-white/20 rounded-full flex items-center justify-center backdrop-blur-sm">
            {icon}
          </div>
          <span className="text-sm text-white/80 bg-white/20 px-3 py-1 rounded-full backdrop-blur-sm">
            {duration}
          </span>
        </div>
        <h3 className="text-xl font-semibold text-white mb-2">{title}</h3>
        <p className="text-white/80 text-sm mb-4">{description}</p>
        <motion.div
          className="inline-flex items-center space-x-2 bg-white/20 hover:bg-white/30 backdrop-blur-sm px-4 py-2 rounded-full text-white transition-all"
          whileHover={{ x: 4 }}
        >
          <Play className="w-4 h-4 fill-white" />
          <span className="text-sm font-medium">Start Session</span>
        </motion.div>
      </div>
      <div className="absolute inset-0 bg-gradient-to-tr from-white/0 to-white/10 opacity-0 group-hover:opacity-100 transition-opacity" />
    </motion.div>
  );
};
