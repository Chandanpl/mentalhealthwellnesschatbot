import { motion } from 'framer-motion';
import { useMood } from '../context/MoodContext';
import { DashboardCard } from '../components/DashboardCard';
import { Button } from '../components/ui/button';
import { Textarea } from '../components/ui/textarea';
import { PenLine, Calendar } from 'lucide-react';

export const Journal = () => {
  const { theme } = useMood();

  return (
    <div className={`min-h-screen bg-gradient-to-br ${theme.bg} pt-16`}>
      <div className="p-6 lg:p-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Daily Journal</h1>
            <p className="text-gray-600">Reflect on your thoughts and emotions</p>
          </div>

          <div className="grid lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2">
              <DashboardCard title="Today's Entry">
                <div className="space-y-4">
                  <Textarea
                    placeholder="How are you feeling today? What's on your mind?"
                    className="min-h-[300px] bg-white/50 resize-none"
                  />
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-gray-500">
                      {new Date().toLocaleDateString('en-US', {
                        weekday: 'long',
                        year: 'numeric',
                        month: 'long',
                        day: 'numeric',
                      })}
                    </span>
                    <Button className="bg-teal-500 hover:bg-teal-600 text-white">
                      <PenLine className="w-4 h-4 mr-2" />
                      Save Entry
                    </Button>
                  </div>
                </div>
              </DashboardCard>
            </div>

            <div className="space-y-6">
              <DashboardCard title="Recent Entries">
                <div className="space-y-3">
                  {[1, 2, 3, 4].map((i) => (
                    <motion.div
                      key={i}
                      className="p-4 bg-white/50 rounded-xl border border-gray-200 hover:border-teal-300 cursor-pointer transition-all"
                      whileHover={{ scale: 1.02 }}
                    >
                      <div className="flex items-center space-x-2 mb-2">
                        <Calendar className="w-4 h-4 text-gray-500" />
                        <span className="text-sm text-gray-600">
                          {new Date(Date.now() - i * 24 * 60 * 60 * 1000).toLocaleDateString(
                            'en-US',
                            { month: 'short', day: 'numeric' }
                          )}
                        </span>
                      </div>
                      <p className="text-sm text-gray-700 line-clamp-2">
                        Today was a good day. I practiced meditation and felt more centered...
                      </p>
                    </motion.div>
                  ))}
                </div>
              </DashboardCard>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};
