/**
 * Theme Configuration
 * Centralized theme constants and utilities
 */

export const colors = {
  // Primary backgrounds
  primary: {
    bg: '#0a0a0a',
    bgDark: '#000000',
    bgLight: '#1a1a1a',
  },
  
  // Secondary backgrounds
  secondary: {
    bg: '#1a1a1a',
    bgHover: '#242424',
  },
  
  // Accent colors
  accent: {
    orange: '#ff6b35',
    orangeDark: '#e85a2a',
    orangeLight: '#ff8555',
    orangeGlow: 'rgba(255, 107, 53, 0.3)',
  },
  
  // Text colors
  text: {
    primary: '#ffffff',
    secondary: '#b0b0b0',
    tertiary: '#808080',
  },
  
  // Border colors
  border: {
    default: '#2a2a2a',
    light: '#3a3a3a',
    accent: '#ff6b35',
  },
  
  // Status colors
  status: {
    success: '#00ff88',
    error: '#ff4444',
    warning: '#ffaa00',
    info: '#44aaff',
  },
};

export const typography = {
  fonts: {
    sans: "'Inter', system-ui, sans-serif",
    mono: "'JetBrains Mono', monospace",
    display: "'Outfit', sans-serif",
  },
  
  sizes: {
    xs: '0.75rem',    // 12px
    sm: '0.875rem',   // 14px
    base: '1rem',     // 16px
    lg: '1.125rem',   // 18px
    xl: '1.25rem',    // 20px
    '2xl': '1.5rem',  // 24px
    '3xl': '1.875rem', // 30px
    '4xl': '2.25rem', // 36px
    '5xl': '3rem',    // 48px
  },
  
  weights: {
    light: 300,
    normal: 400,
    medium: 500,
    semibold: 600,
    bold: 700,
    extrabold: 800,
  },
  
  lineHeights: {
    tight: 1.25,
    normal: 1.5,
    relaxed: 1.75,
    loose: 2,
  },
};

export const spacing = {
  0: '0',
  1: '0.25rem',   // 4px
  2: '0.5rem',    // 8px
  3: '0.75rem',   // 12px
  4: '1rem',      // 16px
  5: '1.25rem',   // 20px
  6: '1.5rem',    // 24px
  8: '2rem',      // 32px
  10: '2.5rem',   // 40px
  12: '3rem',     // 48px
  16: '4rem',     // 64px
  20: '5rem',     // 80px
  24: '6rem',     // 96px
};

export const borderRadius = {
  none: '0',
  sm: '0.375rem',   // 6px
  base: '0.5rem',   // 8px
  md: '0.75rem',    // 12px
  lg: '1rem',       // 16px
  xl: '1.5rem',     // 24px
  '2xl': '2rem',    // 32px
  full: '9999px',
};

export const shadows = {
  sm: '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
  base: '0 1px 3px 0 rgba(0, 0, 0, 0.1)',
  md: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
  lg: '0 10px 15px -3px rgba(0, 0, 0, 0.1)',
  xl: '0 20px 25px -5px rgba(0, 0, 0, 0.1)',
  '2xl': '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
  orangeGlow: '0 0 20px rgba(255, 107, 53, 0.3)',
  orangeGlowLg: '0 0 40px rgba(255, 107, 53, 0.4)',
  innerGlow: 'inset 0 0 20px rgba(255, 107, 53, 0.1)',
};

export const transitions = {
  fast: '150ms ease-in-out',
  base: '200ms ease-in-out',
  slow: '300ms ease-in-out',
  all: 'all 200ms ease-in-out',
};

export const breakpoints = {
  xs: '320px',
  sm: '640px',
  md: '768px',
  lg: '1024px',
  xl: '1280px',
  '2xl': '1536px',
};

export const zIndex = {
  base: 0,
  dropdown: 10,
  sticky: 20,
  fixed: 30,
  modalBackdrop: 40,
  modal: 50,
  popover: 60,
  tooltip: 70,
  notification: 80,
};

/**
 * Get color value by path
 * @param {string} path - Color path (e.g., 'accent.orange')
 */
export const getColor = (path) => {
  const keys = path.split('.');
  let value = colors;
  
  for (const key of keys) {
    value = value[key];
    if (!value) return null;
  }
  
  return value;
};

/**
 * Create gradient background
 * @param {string} from - Start color
 * @param {string} to - End color
 * @param {string} direction - Gradient direction
 */
export const createGradient = (from, to, direction = '135deg') => {
  return `linear-gradient(${direction}, ${from} 0%, ${to} 100%)`;
};

/**
 * Create box shadow with color
 * @param {string} size - Shadow size
 * @param {string} color - Shadow color
 */
export const createShadow = (size = 'md', color = 'rgba(0, 0, 0, 0.1)') => {
  const shadowSizes = {
    sm: '0 1px 2px 0',
    md: '0 4px 6px -1px',
    lg: '0 10px 15px -3px',
    xl: '0 20px 25px -5px',
  };
  
  return `${shadowSizes[size]} ${color}`;
};

/**
 * Media query helper
 * @param {string} breakpoint - Breakpoint name
 */
export const mediaQuery = (breakpoint) => {
  return `@media (min-width: ${breakpoints[breakpoint]})`;
};

export const theme = {
  colors,
  typography,
  spacing,
  borderRadius,
  shadows,
  transitions,
  breakpoints,
  zIndex,
  getColor,
  createGradient,
  createShadow,
  mediaQuery,
};

export default theme;