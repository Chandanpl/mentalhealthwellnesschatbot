import { motion } from 'framer-motion';
import { useMood, MoodType } from '../context/MoodContext';
import { Smile, Frown, Meh, Heart, Zap } from 'lucide-react';

const moodOptions = [
  { type: 'happy' as MoodType, icon: Smile, label: 'Happy', color: 'text-yellow-500' },
  { type: 'calm' as MoodType, icon: Heart, label: 'Calm', color: 'text-teal-500' },
  { type: 'sad' as MoodType, icon: Frown, label: 'Sad', color: 'text-blue-500' },
  { type: 'anxious' as MoodType, icon: Zap, label: 'Anxious', color: 'text-orange-500' },
  { type: 'neutral' as MoodType, icon: Meh, label: 'Neutral', color: 'text-gray-500' },
];

export const MoodTracker = () => {
  const { currentMood, setCurrentMood } = useMood();

  return (
    <div className="w-full">
      <h3 className="text-sm font-medium text-gray-600 mb-3">How are you feeling?</h3>
      <div className="grid grid-cols-5 gap-2">
        {moodOptions.map((mood) => {
          const Icon = mood.icon;
          const isActive = currentMood === mood.type;

          return (
            <motion.button
              key={mood.type}
              onClick={() => setCurrentMood(mood.type)}
              className={`flex flex-col items-center justify-center p-3 rounded-xl border-2 transition-all ${
                isActive
                  ? 'border-current bg-white shadow-lg'
                  : 'border-gray-200 bg-white/50 hover:bg-white'
              } ${mood.color}`}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <Icon className="w-6 h-6 mb-1" />
              <span className="text-xs font-medium text-gray-700">{mood.label}</span>
            </motion.button>
          );
        })}
      </div>
    </div>
  );
};
