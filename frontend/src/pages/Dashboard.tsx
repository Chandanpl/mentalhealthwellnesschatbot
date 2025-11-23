import { motion } from 'framer-motion';
import { useMood } from '../context/MoodContext';
import { DashboardCard } from '../components/DashboardCard';
import { MoodTracker } from '../components/MoodTracker';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Calendar, TrendingUp, MessageCircle, Sparkles } from 'lucide-react';
import { Link } from 'react-router-dom';
import { Button } from '../components/ui/button';

const moodData = [
  { date: 'Mon', score: 7 },
  { date: 'Tue', score: 6 },
  { date: 'Wed', score: 8 },
  { date: 'Thu', score: 7 },
  { date: 'Fri', score: 9 },
  { date: 'Sat', score: 8 },
  { date: 'Sun', score: 8 },
];

export const Dashboard = () => {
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
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              Hey there, Welcome Back
            </h1>
            <p className="text-gray-600">How are you feeling today?</p>
          </div>

          <div className="grid lg:grid-cols-3 gap-6 mb-6">
            <DashboardCard title="Today's Mood" className="lg:col-span-2">
              <MoodTracker />
            </DashboardCard>

            <DashboardCard title="Quick Actions">
              <div className="space-y-3">
                <Link to="/chat">
                  <Button
                    variant="outline"
                    className="w-full justify-start hover:bg-teal-50 hover:border-teal-300"
                  >
                    <MessageCircle className="w-4 h-4 mr-2" />
                    Start Chat
                  </Button>
                </Link>
                <Link to="/meditation">
                  <Button
                    variant="outline"
                    className="w-full justify-start hover:bg-teal-50 hover:border-teal-300"
                  >
                    <Sparkles className="w-4 h-4 mr-2" />
                    Meditate
                  </Button>
                </Link>
                <Link to="/journal">
                  <Button
                    variant="outline"
                    className="w-full justify-start hover:bg-teal-50 hover:border-teal-300"
                  >
                    <Calendar className="w-4 h-4 mr-2" />
                    Journal
                  </Button>
                </Link>
              </div>
            </DashboardCard>
          </div>

          <div className="grid lg:grid-cols-2 gap-6">
            <DashboardCard title="Mood Trend">
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={moodData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                    <XAxis dataKey="date" stroke="#6b7280" />
                    <YAxis stroke="#6b7280" domain={[0, 10]} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: 'rgba(255, 255, 255, 0.9)',
                        border: 'none',
                        borderRadius: '8px',
                        boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
                      }}
                    />
                    <Line
                      type="monotone"
                      dataKey="score"
                      stroke="#14b8a6"
                      strokeWidth={3}
                      dot={{ fill: '#14b8a6', r: 5 }}
                      activeDot={{ r: 7 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </DashboardCard>

            <DashboardCard title="This Week's Summary">
              <div className="space-y-4">
                <div className="flex items-center justify-between p-4 bg-teal-50 rounded-xl">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-teal-500 rounded-lg flex items-center justify-center">
                      <MessageCircle className="w-5 h-5 text-white" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-900">Chat Sessions</p>
                      <p className="text-xs text-gray-600">This week</p>
                    </div>
                  </div>
                  <span className="text-2xl font-bold text-teal-600">12</span>
                </div>

                <div className="flex items-center justify-between p-4 bg-blue-50 rounded-xl">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-blue-500 rounded-lg flex items-center justify-center">
                      <Sparkles className="w-5 h-5 text-white" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-900">Meditation Minutes</p>
                      <p className="text-xs text-gray-600">This week</p>
                    </div>
                  </div>
                  <span className="text-2xl font-bold text-blue-600">85</span>
                </div>

                <div className="flex items-center justify-between p-4 bg-cyan-50 rounded-xl">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-cyan-500 rounded-lg flex items-center justify-center">
                      <TrendingUp className="w-5 h-5 text-white" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-900">Average Mood</p>
                      <p className="text-xs text-gray-600">Out of 10</p>
                    </div>
                  </div>
                  <span className="text-2xl font-bold text-cyan-600">7.6</span>
                </div>
              </div>
            </DashboardCard>
          </div>
        </motion.div>
      </div>
    </div>
  );
};
