import { motion } from 'framer-motion';
import { useMood } from '../context/MoodContext';
import { ChatBox } from '../components/ChatBox';
import { AlertCircle } from 'lucide-react';
import { Button } from '../components/ui/button';

export const Chat = () => {
  const { theme, currentMood } = useMood();

  const getMoodText = () => {
    const moodTexts = {
      happy: 'You seem happy today',
      calm: 'You seem calm today',
      sad: "I'm here to support you",
      anxious: "Let's work through this together",
      neutral: 'How can I help you today?',
    };
    return moodTexts[currentMood];
  };

  return (
    <div className={`min-h-screen bg-gradient-to-br ${theme.bg} pt-16`}>
      {/* Removed Sidebar */}
      <div className="p-6 lg:p-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="max-w-5xl mx-auto"
        >
          <div className="mb-6">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h1 className="text-3xl font-bold text-gray-900 mb-2">Chat with MindMate</h1>
                <p className="text-gray-600">{getMoodText()}</p>
              </div>
              <Button
                size="sm"
                variant="outline"
                className="text-red-600 border-red-200 hover:bg-red-50"
              >
                <AlertCircle className="w-4 h-4 mr-2" />
                Crisis Help
              </Button>
            </div>
            <div
              className="h-2 rounded-full overflow-hidden bg-gray-200"
              style={{ backgroundColor: `${theme.accent}22` }}
            >
              <motion.div
                className="h-full"
                style={{ backgroundColor: theme.accent }}
                initial={{ width: '0%' }}
                animate={{ width: '70%' }}
                transition={{ duration: 1, delay: 0.5 }}
              />
            </div>
          </div>
          <ChatBox />
        </motion.div>
      </div>
    </div>
  );
};