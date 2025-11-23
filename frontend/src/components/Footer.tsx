import { BrainIcon } from 'lucide-react';

export const Footer = () => {
  return (
    <footer className="bg-gray-50 border-t border-gray-200 py-8 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col md:flex-row justify-center items-center space-y-4 md:space-y-0">
          <div className="flex items-center space-x-2">
            <BrainIcon className="w-6 h-6 text-teal-500 fill-white-500 group-hover:text-teal-600 transition-colors" />
            <span className="text-gray-600 text-sm">
              MindMate created by AstraX 
            </span>
          </div>
          <div className="flex space-x-6 text-sm text-gray-600">
          </div>
        </div>
      </div>
    </footer>
  );
};
