import { createContext, useContext, useState, useEffect, ReactNode } from 'react';

export type MoodType = 'happy' | 'calm' | 'sad' | 'anxious' | 'neutral';

interface MoodTheme {
  bg: string;
  accent: string;
  textColor: string;
}

interface MoodContextType {
  currentMood: MoodType;
  setCurrentMood: (mood: MoodType) => void;
  theme: MoodTheme;
}

const moodThemes: Record<MoodType, MoodTheme> = {
  happy: {
    bg: 'from-yellow-100 via-amber-100 to-orange-100',
    accent: '#FFD700',
    textColor: 'text-yellow-900',
  },
  calm: {
    bg: 'from-teal-100 via-cyan-100 to-sky-100',
    accent: '#2DD4BF',
    textColor: 'text-teal-900',
  },
  sad: {
    bg: 'from-blue-100 via-indigo-100 to-slate-100',
    accent: '#60A5FA',
    textColor: 'text-blue-900',
  },
  anxious: {
    bg: 'from-orange-100 via-rose-100 to-pink-100',
    accent: '#FB923C',
    textColor: 'text-orange-900',
  },
  neutral: {
    bg: 'from-slate-100 via-gray-100 to-zinc-100',
    accent: '#94A3B8',
    textColor: 'text-slate-900',
  },
};

const MoodContext = createContext<MoodContextType | undefined>(undefined);

export const MoodProvider = ({ children }: { children: ReactNode }) => {
  const [currentMood, setCurrentMood] = useState<MoodType>(() => {
    const saved = localStorage.getItem('mindmate-mood');
    return (saved as MoodType) || 'neutral';
  });

  useEffect(() => {
    localStorage.setItem('mindmate-mood', currentMood);
  }, [currentMood]);

  const theme = moodThemes[currentMood];

  return (
    <MoodContext.Provider value={{ currentMood, setCurrentMood, theme }}>
      {children}
    </MoodContext.Provider>
  );
};

export const useMood = () => {
  const context = useContext(MoodContext);
  if (!context) {
    throw new Error('useMood must be used within MoodProvider');
  }
  return context;
};
