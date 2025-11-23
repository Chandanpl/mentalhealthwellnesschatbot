import { motion } from 'framer-motion';
import { useMood } from '../context/MoodContext';
import { MeditationCard } from '../components/MeditationCard';
import { Heart, Brain, Moon, Zap } from 'lucide-react';

const meditations = [
	{
		title: 'Calm Mind',
		description: 'Release stress and find inner peace with breathing exercises',
		duration: '10 min',
		color: 'from-teal-400 to-cyan-400',
		icon: <Heart className="w-6 h-6 text-white" />,
	},
	{
		title: 'Focus Flow',
		description: 'Improve concentration and mental clarity for better productivity',
		duration: '15 min',
		color: 'from-blue-400 to-indigo-400',
		icon: <Brain className="w-6 h-6 text-white" />,
	},
	{
		title: 'Sleep Better',
		description: 'Gentle relaxation to prepare your mind and body for restful sleep',
		duration: '20 min',
		color: 'from-indigo-400 to-purple-400',
		icon: <Moon className="w-6 h-6 text-white" />,
	},
	{
		title: 'Stress Relief',
		description: 'Quick techniques to manage anxiety and restore emotional balance',
		duration: '8 min',
		color: 'from-orange-400 to-pink-400',
		icon: <Zap className="w-6 h-6 text-white" />,
	},
];

export const Meditation = () => {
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
							Guided Meditation
						</h1>
						<p className="text-gray-600">
							Choose a session that matches your current needs and find your
							center
						</p>
					</div>

					<div className="grid md:grid-cols-2 gap-6 max-w-6xl">
						{meditations.map((meditation, index) => (
							<motion.div
								key={meditation.title}
								initial={{ opacity: 0, y: 20 }}
								animate={{ opacity: 1, y: 0 }}
								transition={{ delay: index * 0.1 }}
							>
								<MeditationCard {...meditation} />
							</motion.div>
						))}
					</div>

					<motion.div
						className="mt-8 bg-white/70 backdrop-blur-md rounded-2xl p-6 border border-gray-200/50 shadow-sm max-w-6xl"
						initial={{ opacity: 0, y: 20 }}
						animate={{ opacity: 1, y: 0 }}
						transition={{ delay: 0.5 }}
					>
						<h3 className="text-lg font-semibold text-gray-900 mb-2">
							Pro Tip
						</h3>
						<p className="text-gray-600">
							For best results, find a quiet space, use headphones, and practice
							at the same time each day. Consistency is key to building a
							meaningful meditation practice.
						</p>
					</motion.div>
				</motion.div>
			</div>
		</div>
	);
};
