/**
 * useChat Hook
 * Custom hook for managing chat state and logic
 */

import { useState, useCallback, useRef } from 'react';
import { chatAPI, utils } from '../services/api';

export const useChat = () => {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [sessionId] = useState(() => utils.generateSessionId());
  const abortControllerRef = useRef(null);

  /**
   * Send a message
   */
  const sendMessage = useCallback(async (content, options = {}) => {
    if (!content.trim() || isLoading) return;

    // Create user message
    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: content.trim(),
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);
    setError(null);

    try {
      // Create placeholder for assistant message
      const assistantMessageId = Date.now() + 1;
      setMessages((prev) => [
        ...prev,
        {
          id: assistantMessageId,
          role: 'assistant',
          content: '',
          timestamp: new Date().toISOString(),
          context: [],
          images: [],
        },
      ]);

      // Send streaming request
      let fullAnswer = '';
      let context = [];
      let images = [];

      await chatAPI.sendStreamingQuery(
        content.trim(),
        {
          sessionId,
          topK: options.topK || 5,
          includeImages: options.includeImages !== false,
        },
        (data) => {
          if (data.type === 'context') {
            context = data.data;
          } else if (data.type === 'answer') {
            fullAnswer += data.data;
            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === assistantMessageId
                  ? { ...msg, content: fullAnswer, context, images }
                  : msg
              )
            );
          } else if (data.type === 'error') {
            throw new Error(data.data);
          }
        }
      );
    } catch (err) {
      console.error('Chat error:', err);
      setError(err.message || 'Failed to get response');
      // Remove placeholder message on error
      setMessages((prev) => prev.slice(0, -1));
    } finally {
      setIsLoading(false);
    }
  }, [isLoading, sessionId]);

  /**
   * Clear all messages
   */
  const clearMessages = useCallback(() => {
    setMessages([]);
    setError(null);
  }, []);

  /**
   * Delete a specific message
   */
  const deleteMessage = useCallback((messageId) => {
    setMessages((prev) => prev.filter((msg) => msg.id !== messageId));
  }, []);

  /**
   * Retry last message
   */
  const retryLastMessage = useCallback(() => {
    if (messages.length < 2) return;
    
    // Get the last user message
    const lastUserMessage = [...messages]
      .reverse()
      .find((msg) => msg.role === 'user');
    
    if (lastUserMessage) {
      // Remove messages after the last user message
      setMessages((prev) => 
        prev.filter((msg) => msg.timestamp <= lastUserMessage.timestamp)
      );
      
      // Resend
      sendMessage(lastUserMessage.content);
    }
  }, [messages, sendMessage]);

  /**
   * Stop current generation
   */
  const stopGeneration = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setIsLoading(false);
  }, []);

  /**
   * Export chat history
   */
  const exportChat = useCallback(() => {
    const chatData = {
      sessionId,
      messages,
      exportedAt: new Date().toISOString(),
    };
    
    const blob = new Blob([JSON.stringify(chatData, null, 2)], {
      type: 'application/json',
    });
    
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `chat-${sessionId}-${Date.now()}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }, [sessionId, messages]);

  return {
    messages,
    isLoading,
    error,
    sessionId,
    sendMessage,
    clearMessages,
    deleteMessage,
    retryLastMessage,
    stopGeneration,
    exportChat,
  };
};

export default useChat;