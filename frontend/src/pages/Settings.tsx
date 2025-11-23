import { motion } from 'framer-motion';
import { useMood } from '../context/MoodContext';
import { DashboardCard } from '../components/DashboardCard';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Switch } from '../components/ui/switch';
import { LogOut, User, Bell, Palette } from 'lucide-react';

export const Settings = () => {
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
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Settings</h1>
            <p className="text-gray-600">Manage your account and preferences</p>
          </div>

          <div className="max-w-3xl space-y-6">
            <DashboardCard title="Profile Information">
              <div className="space-y-4">
                <div className="flex items-center space-x-4 mb-6">
                  <div className="w-20 h-20 bg-gradient-to-br from-teal-400 to-cyan-400 rounded-full flex items-center justify-center">
                    <User className="w-10 h-10 text-white" />
                  </div>
                  <Button variant="outline">Change Photo</Button>
                </div>

                <div>
                  <Label htmlFor="name">Full Name</Label>
                  <Input id="name" defaultValue="Alex Johnson" className="mt-1 bg-white/50" />
                </div>

                <div>
                  <Label htmlFor="email">Email</Label>
                  <Input
                    id="email"
                    type="email"
                    defaultValue="alex@example.com"
                    className="mt-1 bg-white/50"
                  />
                </div>

                <Button className="bg-teal-500 hover:bg-teal-600 text-white">
                  Save Changes
                </Button>
              </div>
            </DashboardCard>

            <DashboardCard title="Theme Preferences">
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <Palette className="w-5 h-5 text-gray-600" />
                    <div>
                      <p className="font-medium text-gray-900">Auto Theme (Mood-Based)</p>
                      <p className="text-sm text-gray-600">
                        Theme changes based on your current mood
                      </p>
                    </div>
                  </div>
                  <Switch defaultChecked />
                </div>

                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-gray-900">Dark Mode</p>
                    <p className="text-sm text-gray-600">Use dark theme across the app</p>
                  </div>
                  <Switch />
                </div>
              </div>
            </DashboardCard>

            <DashboardCard title="Notifications">
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <Bell className="w-5 h-5 text-gray-600" />
                    <div>
                      <p className="font-medium text-gray-900">Daily Reminders</p>
                      <p className="text-sm text-gray-600">Get reminded to check in daily</p>
                    </div>
                  </div>
                  <Switch defaultChecked />
                </div>

                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-gray-900">Meditation Reminders</p>
                    <p className="text-sm text-gray-600">Notifications for meditation sessions</p>
                  </div>
                  <Switch defaultChecked />
                </div>

                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-gray-900">Weekly Reports</p>
                    <p className="text-sm text-gray-600">Receive weekly mood summaries</p>
                  </div>
                  <Switch />
                </div>
              </div>
            </DashboardCard>

            <DashboardCard title="Account">
              <div className="space-y-4">
                <Button variant="outline" className="w-full justify-start text-red-600 border-red-200 hover:bg-red-50">
                  <LogOut className="w-4 h-4 mr-2" />
                  Sign Out
                </Button>
              </div>
            </DashboardCard>
          </div>
        </motion.div>
      </div>
    </div>
  );
};
