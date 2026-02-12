/**
 * Loading Indicator Component
 */

import React from 'react';
import { motion } from 'framer-motion';

const LoadingIndicator = () => {
  return (
    <div className="flex items-start space-x-3">
      <div className="w-10 h-10 rounded-lg bg-secondary-bg border border-accent-orange flex items-center justify-center">
        <svg className="w-5 h-5 text-accent-orange" viewBox="0 0 24 24">
          <path
            fill="currentColor"
            d="M12,4V2A10,10 0 0,0 2,12H4A8,8 0 0,1 12,4Z"
          >
            <animateTransform
              attributeName="transform"
              type="rotate"
              from="0 12 12"
              to="360 12 12"
              dur="1s"
              repeatCount="indefinite"
            />
          </path>
        </svg>
      </div>
      <div className="flex-1 bg-secondary-bg border border-border rounded-2xl p-4">
        <div className="flex items-center space-x-2">
          <motion.div
            className="w-2 h-2 bg-accent-orange rounded-full"
            animate={{ scale: [1, 1.2, 1] }}
            transition={{ duration: 0.8, repeat: Infinity, delay: 0 }}
          />
          <motion.div
            className="w-2 h-2 bg-accent-orange rounded-full"
            animate={{ scale: [1, 1.2, 1] }}
            transition={{ duration: 0.8, repeat: Infinity, delay: 0.2 }}
          />
          <motion.div
            className="w-2 h-2 bg-accent-orange rounded-full"
            animate={{ scale: [1, 1.2, 1] }}
            transition={{ duration: 0.8, repeat: Infinity, delay: 0.4 }}
          />
          <span className="text-sm text-text-secondary ml-2">
            Analyzing documents...
          </span>
        </div>
      </div>
    </div>
  );
};

export default LoadingIndicator;