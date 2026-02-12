/**
 * Image Display Component
 */

import React, { useState } from 'react';
import { X, ZoomIn } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const ImageDisplay = ({ imagePath }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <>
      <div className="relative group cursor-pointer" onClick={() => setIsExpanded(true)}>
        <img
          src={imagePath}
          alt="Document image"
          className="rounded-lg border border-border max-w-md w-full transition-all group-hover:border-accent-orange"
        />
        <div className="absolute inset-0 bg-black/50 opacity-0 group-hover:opacity-100 transition-opacity rounded-lg flex items-center justify-center">
          <ZoomIn className="w-8 h-8 text-white" />
        </div>
      </div>

      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/90 z-50 flex items-center justify-center p-4"
            onClick={() => setIsExpanded(false)}
          >
            <button
              className="absolute top-4 right-4 p-2 bg-secondary-bg rounded-lg hover:bg-secondary-bg-hover"
              onClick={() => setIsExpanded(false)}
            >
              <X className="w-6 h-6 text-white" />
            </button>
            <motion.img
              initial={{ scale: 0.8 }}
              animate={{ scale: 1 }}
              exit={{ scale: 0.8 }}
              src={imagePath}
              alt="Document image expanded"
              className="max-w-full max-h-full object-contain rounded-lg"
              onClick={(e) => e.stopPropagation()}
            />
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
};

export default ImageDisplay;