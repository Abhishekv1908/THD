/**
 * Input Area Component
 * Handles user input with auto-resize textarea
 */

import React, { useRef, useEffect } from 'react';
import { Send, Loader2, Paperclip } from 'lucide-react';
import { motion } from 'framer-motion';

const InputArea = ({ 
  value, 
  onChange, 
  onSend, 
  isLoading = false,
  placeholder = "Ask a question about your documents..." 
}) => {
  const textareaRef = useRef(null);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [value]);

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleSend = () => {
    if (value.trim() && !isLoading) {
      onSend();
    }
  };

  return (
    <div className="border-t border-border bg-secondary-bg">
      <div className="max-w-4xl mx-auto px-4 py-4">
        <div className="flex items-end space-x-3">
          {/* Textarea Container */}
          <div className="flex-1 relative">
            <textarea
              ref={textareaRef}
              value={value}
              onChange={(e) => onChange(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder={placeholder}
              disabled={isLoading}
              rows={1}
              className="input-field resize-none min-h-[48px] max-h-[200px] pr-12 overflow-y-auto"
              style={{ height: 'auto' }}
            />
            
            {/* Optional: Attach button (for future file upload) */}
            {/* <button
              className="absolute right-3 bottom-3 p-2 text-text-tertiary hover:text-text-primary transition-colors rounded-lg hover:bg-primary-bg-light"
              title="Attach file (coming soon)"
              disabled
            >
              <Paperclip className="w-5 h-5" />
            </button> */}
          </div>

          {/* Send Button */}
          <motion.button
            onClick={handleSend}
            disabled={!value.trim() || isLoading}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="btn-primary flex items-center justify-center space-x-2 h-12 px-6 disabled:opacity-50 disabled:cursor-not-allowed min-w-[100px]"
          >
            {isLoading ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                <span>Sending</span>
              </>
            ) : (
              <>
                <Send className="w-5 h-5" />
                <span>Send</span>
              </>
            )}
          </motion.button>
        </div>

        {/* Helper Text */}
        <div className="flex items-center justify-between mt-2">
          <p className="text-xs text-text-tertiary">
            Press <kbd className="px-1.5 py-0.5 bg-primary-bg-light border border-border rounded text-xs">Enter</kbd> to send, 
            <kbd className="px-1.5 py-0.5 bg-primary-bg-light border border-border rounded text-xs ml-1">Shift+Enter</kbd> for new line
          </p>
          
          {/* Character count (optional) */}
          {value.length > 0 && (
            <p className="text-xs text-text-tertiary">
              {value.length} characters
            </p>
          )}
        </div>
      </div>
    </div>
  );
};

export default InputArea;