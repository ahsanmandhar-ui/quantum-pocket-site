import React from 'react';
import ReactDOM from 'react-dom/client';
import QuantumSimulator from './QuantumSimulator';

// Create root element for React app
const root = ReactDOM.createRoot(document.getElementById('quantum-simulator-root'));

// Render the Quantum Simulator component
root.render(
  <React.StrictMode>
    <QuantumSimulator />
  </React.StrictMode>
);
