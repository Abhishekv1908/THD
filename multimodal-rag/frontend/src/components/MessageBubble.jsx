/**
 * Message Bubble Component
 * Displays individual chat messages
 */

import React, { useState } from 'react';
import { User, Bot, Copy, Check, ChevronDown, ChevronUp } from 'lucide-react';
import { motion } from 'framer-motion';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import ImageDisplay from './ImageDisplay';

const MessageBubble = ({ message }) => {
  const [copied, setCopied] = useState(false);
  const [showContext, setShowContext] = useState(false);
  const isUser = message.role === 'user';

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      <div className={`flex space-x-3 max-w-[85%] ${isUser ? 'flex-row-reverse space-x-reverse' : ''}`}>
        {/* Avatar */}
        <div className={`w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0 ${
          isUser ? 'bg-gradient-orange' : 'bg-secondary-bg border border-accent-orange'
        }`}>
          {isUser ? (
            <User className="w-5 h-5 text-white" />
          ) : (
            <Bot className="w-5 h-5 text-accent-orange" />
          )}
        </div>

        {/* Message Content */}
        <div className="flex-1 space-y-2">
          <div className={`rounded-2xl p-4 ${
            isUser
              ? 'bg-gradient-orange text-white'
              : 'bg-secondary-bg border border-border'
          }`}>
            <div className="prose prose-invert max-w-none markdown-content">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {message.content}
              </ReactMarkdown>
            </div>
          </div>

          {/* Context and Images for Assistant Messages */}
          {!isUser && (message.context?.length > 0 || message.images?.length > 0) && (
            <div className="space-y-2">
              {/* Images */}
              {message.images && message.images.length > 0 && (
                <div className="space-y-2">
                  {message.images.map((imagePath, idx) => (
                    <ImageDisplay key={idx} imagePath={imagePath} />
                  ))}
                </div>
              )}

              {/* Context Toggle */}
              {message.context && message.context.length > 0 && (
                <button
                  onClick={() => setShowContext(!showContext)}
                  className="flex items-center space-x-2 text-sm text-text-secondary hover:text-text-primary transition-colors"
                >
                  {showContext ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                  <span>{showContext ? 'Hide' : 'Show'} sources ({message.context.length})</span>
                </button>
              )}

              {/* Context Details */}
              {showContext && message.context && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                  className="space-y-2"
                >
                  {message.context.map((ctx, idx) => (
                    <div key={idx} className="bg-primary-bg-light border border-border rounded-lg p-3 text-sm">
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex-1">
                          <span className="font-medium text-accent-orange">{ctx.source}</span>
                          {ctx.page_number && (
                            <span className="text-text-tertiary ml-2">Page {ctx.page_number}</span>
                          )}
                        </div>
                        <span className="text-xs text-text-tertiary">
                          Score: {(ctx.score * 100).toFixed(1)}%
                        </span>
                      </div>
                      <p className="text-text-secondary line-clamp-3">{ctx.text}</p>
                    </div>
                  ))}
                </motion.div>
              )}
            </div>
          )}

          {/* Actions */}
          <div className="flex items-center space-x-2">
            <span className="text-xs text-text-tertiary">
              {new Date(message.timestamp).toLocaleTimeString()}
            </span>
            {!isUser && (
              <button
                onClick={handleCopy}
                className="p-1 hover:bg-secondary-bg rounded transition-colors"
                title="Copy message"
              >
                {copied ? (
                  <Check className="w-4 h-4 text-status-success" />
                ) : (
                  <Copy className="w-4 h-4 text-text-tertiary hover:text-text-primary" />
                )}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default MessageBubble;