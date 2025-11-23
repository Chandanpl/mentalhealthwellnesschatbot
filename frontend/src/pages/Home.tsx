import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import {  MessageCircle, TrendingUp, Sparkles, BrainIcon } from 'lucide-react';
import { useState } from 'react';

export const Home = () => {
  // Chat state
  const [messages, setMessages] = useState([
    { sender: 'bot', text: "Hello! I'm your MindMate companion. How are you feeling today?" }
  ]);
  const [input, setInput] = useState('');
  const [count, setCount] = useState(0);
  const maxFreeMessages = 3;

  const handleSend = () => {
    if (!input.trim()) return;
    if (count >= maxFreeMessages) return;
    setMessages([...messages, { sender: 'user', text: input }]);
    setInput('');
    setCount(count + 1);

    // Simulate bot reply
    setTimeout(() => {
      setMessages(msgs => [
        ...msgs,
        { sender: 'bot', text: "Thank you for sharing. Would you like to continue? 😊" }
      ]);
    }, 800);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-teal-50 via-cyan-50 to-blue-50">
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <motion.div
          className="absolute top-20 left-10 w-72 h-72 bg-teal-200/30 rounded-full blur-3xl"
          animate={{
            scale: [1, 1.2, 1],
            x: [0, 30, 0],
            y: [0, -20, 0],
          }}
          transition={{ duration: 8, repeat: Infinity, ease: 'easeInOut' }}
        />
        <motion.div
          className="absolute bottom-20 right-10 w-96 h-96 bg-blue-200/30 rounded-full blur-3xl"
          animate={{
            scale: [1, 1.3, 1],
            x: [0, -40, 0],
            y: [0, 30, 0],
          }}
          transition={{ duration: 10, repeat: Infinity, ease: 'easeInOut' }}
        />
      </div>

      <div className="relative pt-32 pb-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <motion.div
            className="text-center mb-16"
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <motion.div
              className="inline-block mb-6"
              animate={{ rotate: [0, 5, -5, 0] }}
              transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut' }}
            >
              <BrainIcon className="w-16 h-16 text-teal-500 fill-white-500 mx-auto" />
            </motion.div>
            <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6 leading-tight font-verdana">
              Your AI companion for calm,
              <br />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-teal-500 to-cyan-500 font-verdana">
                clarity, and emotional balance
              </span>
            </h1>
            <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto font-mono">
              Experience personalized emotional support, guided meditation, and mindful conversations
              with MindMate's AI-powered wellness platform.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center font-mono">
              <Link to="/chat">
                <Button size="lg" className="bg-teal-500 hover:bg-teal-600 text-white text-lg px-8 py-6">
                  Start Chat
                </Button>
              </Link>
              <Link to="/register">
                <Button
                  size="lg"
                  variant="outline"
                  className="border-2 border-teal-500 text-teal-600 hover:bg-teal-50 text-lg px-8 py-6"
                >
                  Sign Up Free
                </Button>
              </Link>
            </div>
          </motion.div>

          <motion.div
            className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto"
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.3 }}
          >
            {[
              {
                icon: MessageCircle,
                title: 'Emotional Support AI',
                description: 'Chat with our empathetic AI for instant emotional support and guidance.',
                color: 'from-teal-400 to-cyan-400',
              },
              {
                icon: Sparkles,
                title: 'Guided Meditation',
                description: 'Access personalized meditation sessions tailored to your emotional state.',
                color: 'from-blue-400 to-indigo-400',
              },
              {
                icon: TrendingUp,
                title: 'Mood Tracking',
                description: 'Monitor your emotional journey with intuitive mood tracking and insights.',
                color: 'from-cyan-400 to-sky-400',
              },
            ].map((feature, index) => {
              const Icon = feature.icon;
              return (
                <motion.div
                  key={feature.title}
                  className="bg-white/70 backdrop-blur-md rounded-2xl p-8 border border-gray-200/50 shadow-lg hover:shadow-xl transition-shadow"
                  whileHover={{ y: -5, scale: 1.02 }}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.5 + index * 0.1 }}
                >
                  <div
                    className={`w-14 h-14 rounded-xl bg-gradient-to-br ${feature.color} flex items-center justify-center mb-4`}
                  >
                    <Icon className="w-7 h-7 text-white" />
                  </div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-3 font-verdana">{feature.title}</h3>
                  <p className="text-gray-600 font-mono">{feature.description}</p>
                </motion.div>
              );
            })}
          </motion.div>

          {/* Chat Section */}
          <div className="mt-16 max-w-2xl mx-auto bg-white/80 rounded-2xl shadow-lg p-6">
            <h2 className="text-2xl font-bold mb-4 text-teal-600 font-verdana">Try MindMate Chat</h2>
            <div className="h-64 overflow-y-auto mb-4 flex flex-col gap-2">
              {messages.map((msg, idx) => (
                <div
                  key={idx}
                  className={`p-3 rounded-lg max-w-xs ${
                    msg.sender === 'bot'
                      ? 'bg-teal-100 text-gray-800 self-start'
                      : 'bg-cyan-200 text-gray-900 self-end'
                  }`}
                >
                  {msg.text}
                </div>
              ))}
            </div>
            {count < maxFreeMessages ? (
              <div className="flex gap-2">
                <input
                  className="flex-1 border rounded-lg px-3 py-2 font-mono"
                  type="text"
                  value={input}
                  placeholder="Type your message..."
                  onChange={e => setInput(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && handleSend()}
                  disabled={count >= maxFreeMessages}
                />
                <Button
                  className="bg-teal-500 hover:bg-teal-600 text-white"
                  onClick={handleSend}
                  disabled={count >= maxFreeMessages}
                >
                  Send
                </Button>
              </div>
            ) : (
              <div className="text-center mt-4">
                <p className="text-teal-700 font-semibold mb-2">
                  Free trial ended. Please <Link to="/login" className="underline text-cyan-600">sign in</Link> to continue chatting!
                </p>
                <Link to="/login">
                  <Button className="bg-cyan-500 hover:bg-cyan-600 text-white">Sign In</Button>
                </Link>
              </div>
            )}
            <div className="text-xs text-gray-500 mt-2 text-right">
              {maxFreeMessages - count} free messages left
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
