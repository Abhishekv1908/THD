/**
 * Sidebar Component
 * Settings and chat history sidebar
 */

import React, { useState } from 'react';
import { X, Settings, Trash2, Download, Sun, Moon, Sliders } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const Sidebar = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState('settings');

  const tabs = [
    { id: 'settings', label: 'Settings', icon: Settings },
    { id: 'history', label: 'History', icon: Download },
  ];

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm z-40"
          />

          {/* Sidebar */}
          <motion.div
            initial={{ x: 320 }}
            animate={{ x: 0 }}
            exit={{ x: 320 }}
            transition={{ type: 'spring', damping: 25, stiffness: 200 }}
            className="fixed right-0 top-0 bottom-0 w-80 bg-secondary-bg border-l border-border shadow-2xl z-50 flex flex-col"
          >
            {/* Header */}
            <div className="flex items-center justify-between p-4 border-b border-border">
              <h2 className="text-lg font-semibold text-text-primary">Settings</h2>
              <button
                onClick={onClose}
                className="p-2 hover:bg-primary-bg-light rounded-lg transition-colors"
              >
                <X className="w-5 h-5 text-text-secondary" />
              </button>
            </div>

            {/* Tabs */}
            <div className="flex border-b border-border">
              {tabs.map((tab) => {
                const Icon = tab.icon;
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`flex-1 flex items-center justify-center space-x-2 py-3 transition-colors ${
                      activeTab === tab.id
                        ? 'text-accent-orange border-b-2 border-accent-orange'
                        : 'text-text-secondary hover:text-text-primary'
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    <span className="text-sm font-medium">{tab.label}</span>
                  </button>
                );
              })}
            </div>

            {/* Content */}
            <div className="flex-1 overflow-y-auto p-4 space-y-6">
              {activeTab === 'settings' && (
                <>
                  {/* Model Settings */}
                  <div className="space-y-3">
                    <h3 className="text-sm font-semibold text-text-primary flex items-center">
                      <Sliders className="w-4 h-4 mr-2 text-accent-orange" />
                      Model Settings
                    </h3>
                    
                    <div className="space-y-2">
                      <label className="block text-sm text-text-secondary">
                        Results Count
                      </label>
                      <input
                        type="range"
                        min="1"
                        max="10"
                        defaultValue="5"
                        className="w-full accent-accent-orange"
                      />
                      <div className="flex justify-between text-xs text-text-tertiary">
                        <span>1</span>
                        <span>10</span>
                      </div>
                    </div>

                    <div className="space-y-2">
                      <label className="block text-sm text-text-secondary">
                        Include Images
                      </label>
                      <label className="relative inline-flex items-center cursor-pointer">
                        <input type="checkbox" defaultChecked className="sr-only peer" />
                        <div className="w-11 h-6 bg-primary-bg-light peer-focus:outline-none peer-focus:ring-2 peer-focus:ring-accent-orange rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-accent-orange"></div>
                      </label>
                    </div>
                  </div>

                  {/* Appearance */}
                  <div className="space-y-3">
                    <h3 className="text-sm font-semibold text-text-primary">
                      Appearance
                    </h3>
                    <div className="grid grid-cols-2 gap-2">
                      <button className="flex items-center justify-center space-x-2 p-3 bg-primary-bg-light border border-accent-orange rounded-lg">
                        <Moon className="w-4 h-4" />
                        <span className="text-sm">Dark</span>
                      </button>
                      <button className="flex items-center justify-center space-x-2 p-3 bg-primary-bg-light border border-border rounded-lg hover:border-accent-orange transition-colors">
                        <Sun className="w-4 h-4" />
                        <span className="text-sm">Light</span>
                      </button>
                    </div>
                  </div>

                  {/* About */}
                  <div className="space-y-2 p-3 bg-primary-bg-light rounded-lg border border-border">
                    <h3 className="text-sm font-semibold text-text-primary">About</h3>
                    <p className="text-xs text-text-secondary">
                      Multimodal RAG Application v1.0.0
                    </p>
                    <p className="text-xs text-text-tertiary">
                      Enterprise-grade AI document assistant
                    </p>
                  </div>
                </>
              )}

              {activeTab === 'history' && (
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <h3 className="text-sm font-semibold text-text-primary">
                      Chat History
                    </h3>
                    <button className="text-xs text-status-error hover:underline flex items-center space-x-1">
                      <Trash2 className="w-3 h-3" />
                      <span>Clear All</span>
                    </button>
                  </div>
                  
                  <div className="text-center py-8">
                    <p className="text-sm text-text-tertiary">
                      No chat history yet
                    </p>
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
};

export default Sidebar;